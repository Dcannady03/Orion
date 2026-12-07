"""
Orion Core

Responsible for:
- Booting Orion
- Initializing core services
- Displaying startup information
- Running the main command loop

Author:
Daniel Cannady

Project:
Orion AI Operating System
"""

from orion.core.config import ConfigManager
from orion.core.paths import OrionPaths
from orion.core.profile import ProfileManager
from orion.core.router import CommandRouter
from orion.application.commands.ai_team_commands import AiTeamApplicationHandler
from orion.application.capabilities import default_capability_registry
from orion.application.events import (
    DiagnosticEventLogger,
    EventApplicationHandler,
    EventBus,
    EventFactory,
    EventPublisher,
    EventStore,
)
from orion.application.goals import (
    GoalApplicationHandler,
    GoalEngine,
    GoalProposalApplicationHandler,
    GoalProposalRepository,
    GoalProposalService,
    GoalProposalTranslator,
)
from orion.application.missions import (
    LessonLibrary,
    LessonReflector,
    MissionApplicationHandler,
    MissionCoordinationRepository,
    MissionCoordinator,
    MissionRepository,
    MissionService,
)
from orion.application.observability.handler import ObservabilityApplicationHandler
from orion.intelligence.factory import AIProviderFactory
from orion.intelligence.brain import Brain
from orion.agents import AgentManager, WorkspaceTeamDraftStore, built_in_agents
from orion.services.registry import ServiceRegistry
from orion.services.briefing import BriefingService, SystemBriefingProvider
from orion.services.home import HomeService
from orion.services.git_service import GitService
from orion.services.update import UpdateService
from orion.services.weather import WeatherBriefingProvider, WeatherService
from orion.services.calendar import (
    CalendarBriefingProvider, CalendarProvider, CalendarService,
    GoogleCalendarClient, MicrosoftCalendarClient,
)
from orion.services.workspace import WorkspaceManager
from orion.services.ai_control import AIControlService
from orion.services.provider_manager import ProviderManager
from orion.services.ai_routing import AIRoutingService
from orion.services.ai_performance import AIPerformanceStore
from orion.services.team import TeamOrchestrator, TeamTaskStore
from orion.services.team_roles import TeamRoleRegistry
from orion.services.vault import VaultService
from orion.services.connect import ConnectService, ConnectBriefingProvider, DiscordWebhookClient
from orion.services.email import EmailBriefingProvider, build_email_service
from orion.services.request_router import RequestRouterService
from orion.services.project_context import ProjectContext
from orion.services.task_manager import TaskManager
from orion.services.codex_bridge import CodexBridge, CodexBridgeStore
from orion.services.execution_engines import ExecutionEngineService
from orion.services.image import ImageProviderRegistry, ImageService, ImageStore
from orion.services.image_openai import OpenAIImageAdapter
from orion.services.companion import CompanionSettings, ActionTrustStore
from orion.services.discovery import (
    ApplicationCatalog, ApplicationDiscoveryService, ApplicationMatcher, ApplicationLauncherService,
)
from orion.server.config import ServerConfig
from orion.server.aiohttp_server import LocalApiServer
from orion.server.logging import setup_server_logging
from orion.memory.session import SessionMemory
from orion.conversation import ConversationService
from orion.knowledge import KnowledgeIndex
from orion.plugins.manager import PluginManager
from orion.actions import ActionHistory, ActionService, PolicyDecision
from orion.command_center import (
    CommandCenterJobUpdateAdapter,
    CommandCenterService,
    CommandCenterTeamIntegrationService,
    FileCommandCenterRepository,
)
from orion.ui.console import Console
from datetime import datetime
from pathlib import Path
import importlib
import signal
import subprocess
import sys
import threading
from orion.interfaces.discord import DiscordBotInterface, DiscordImagePolicy


class Orion:
    """Main Orion application."""

    def __init__(self):
        # Load immutable application defaults plus mutable user data.
        self.paths = OrionPaths()
        self.paths.ensure()
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load()

        # Load user profile
        self.profile_manager = ProfileManager()
        self.profile = self.profile_manager.load()

        # Orion information
        self.name = self.config_manager.get("orion.name", "Orion")
        self.version = self.config_manager.get("orion.version", "0.0.1")
        self.codename = self.config_manager.get(
            "orion.codename",
            "First Light"
        )

        # User profile
        self.user_name = self.profile_manager.name

        # System status
        self.status = "READY"

        # Shared service registry
        self.services = ServiceRegistry()
        events_enabled = bool(self.config_manager.get("events.enabled", True))
        store_enabled = bool(self.config_manager.get(
            "events.store_enabled",
            True,
        ))
        max_event_bytes = int(self.config_manager.get(
            "events.max_event_bytes",
            65_536,
        ))
        self.event_factory = self.services.register(
            "event_factory",
            EventFactory(max_event_bytes=max_event_bytes),
        )
        self.event_store = (
            self.services.register(
                "event_store",
                EventStore(
                    self.paths.events,
                    forbidden_root=self.paths.install_root,
                    max_event_bytes=max_event_bytes,
                    history_default_limit=int(self.config_manager.get(
                        "events.history_default_limit",
                        100,
                    )),
                    history_max_limit=int(self.config_manager.get(
                        "events.history_max_limit",
                        1_000,
                    )),
                ),
            )
            if store_enabled
            else None
        )
        self.event_bus = self.services.register(
            "event_bus",
            EventBus(self.event_store),
        )
        if bool(self.config_manager.get("events.diagnostic_logging", True)):
            self.event_bus.subscribe(
                DiagnosticEventLogger(),
                name="diagnostic_logger",
            )
        self.event_publisher = self.services.register(
            "event_publisher",
            EventPublisher(
                self.event_factory,
                self.event_bus,
                enabled=events_enabled,
            ),
        )
        self.event_application = self.services.register(
            "event_application",
            EventApplicationHandler(
                self.event_bus,
                self.event_store,
                enabled=events_enabled,
            ),
        )

        # Phase 2 services and skills
        workspace_root = self.config_manager.get("workspace.default_path", ".")
        self.workspace_manager = self.services.register(
            "workspace", WorkspaceManager(workspace_root)
        )
        self.session_memory = self.services.register(
            "session_memory", SessionMemory()
        )
        self.conversation = self.services.register(
            "conversation", ConversationService(self.workspace_manager.root)
        )
        self.code_skill = None
        self.search_skill = None
        self.project_context = self.services.register(
            "project_context", ProjectContext(self.workspace_manager.root)
        )
        self.task_manager = self.services.register(
            "task_manager", TaskManager(self.workspace_manager.root)
        )
        self.knowledge_index = self.services.register(
            "knowledge_index", KnowledgeIndex(self.workspace_manager.root)
        )
        self.action_history = ActionHistory(self.workspace_manager.root)
        self.action_service = self.services.register(
            "actions", ActionService(self.action_history)
        )
        self.companion_settings = self.services.register(
            "companion_settings", CompanionSettings(self.workspace_manager.root)
        )
        self.action_trust = self.services.register(
            "action_trust", ActionTrustStore(self.workspace_manager.root)
        )
        self.action_service.register_handler(
            "echo", lambda action: action.parameters.get("message", "")
        )
        self.action_service.register_handler(
            "protected_echo", lambda action: action.parameters.get("message", "")
        )
        self.action_service.approval.set_policy(
            "protected_echo", PolicyDecision.REQUIRE_APPROVAL,
            "Protected demonstration actions require explicit approval.",
        )

        self.git_service = self.services.register(
            "git", GitService(self.workspace_manager.root)
        )
        install_root = Path(__file__).resolve().parents[2]
        self.install_git_service = GitService(install_root)
        self.update_service = self.services.register(
            "update",
            UpdateService(
                install_root,
                repository=self.config_manager.get("update.repository", "Dcannady03/Orion"),
                channel=self.config_manager.get("update.channel", "main"),
            ),
        )

        # Phase 3 application discovery and launch services. The catalog is
        # generated from Windows Start Menu/Desktop shortcuts and augmented by
        # user aliases rather than a hardcoded application list.
        self.application_catalog = self.services.register(
            "application_catalog", ApplicationCatalog(self.workspace_manager.root)
        )
        self.discovery_service = self.services.register(
            "discovery", ApplicationDiscoveryService(self.application_catalog)
        )
        self.application_matcher = self.services.register(
            "application_matcher", ApplicationMatcher(self.application_catalog)
        )
        self.application_launcher = self.services.register(
            "application_launcher", ApplicationLauncherService(self.application_matcher)
        )

        # Morning Star briefing providers contribute independently. Startup only
        # knows how to render the resulting briefing, not where facts came from.
        self.briefing_service = self.services.register("briefing", BriefingService())
        self.briefing_service.register_provider(SystemBriefingProvider(self))

        # Weather is Orion's first external information service. It uses the
        # profile location by default and contributes through Morning Star's
        # provider contract. Network failures are isolated by BriefingService.
        weather_location = (
            self.config_manager.get("weather.location", "")
            or self.profile_manager.get("location", "")
        )
        weather_units = self.config_manager.get("weather.units", "imperial")
        weather_timeout = float(self.config_manager.get("weather.timeout_seconds", 5.0))
        from orion.services.weather import OpenMeteoClient
        self.weather_service = self.services.register(
            "weather", WeatherService(
                weather_location,
                units=weather_units,
                client=OpenMeteoClient(timeout=weather_timeout),
                user_name=self.user_name,
            ),
        )
        self.briefing_service.register_provider(WeatherBriefingProvider(self.weather_service))

        # Constellation keeps Calendar provider-neutral. Google and Microsoft
        # may be enabled independently and their events are merged by time.
        calendar_enabled = bool(self.config_manager.get("calendar.enabled", False))
        calendar_timezone = self.config_manager.get("calendar.timezone", "") or self.profile_manager.timezone
        calendar_providers = []

        google_enabled = bool(self.config_manager.get("calendar.google.enabled", calendar_enabled))
        calendar_providers.append(CalendarProvider(
            "google",
            self.config_manager.get("calendar.google.name", "Personal Google"),
            GoogleCalendarClient(
                self.config_manager.get("calendar.google.credentials_path", "config/google-calendar-credentials.json"),
                str(self.paths.user_file(self.config_manager.get("calendar.google.token_path", "google-calendar-token.json"), category="tokens")),
            ),
            self.config_manager.get("calendar.google.calendar_id", "primary"),
            google_enabled,
        ))

        microsoft_enabled = bool(self.config_manager.get("calendar.microsoft.enabled", False))
        calendar_providers.append(CalendarProvider(
            "microsoft",
            self.config_manager.get("calendar.microsoft.name", "Personal Outlook"),
            MicrosoftCalendarClient(
                self.config_manager.get("calendar.microsoft.client_id", ""),
                str(self.paths.user_file(self.config_manager.get("calendar.microsoft.token_path", "microsoft-calendar-token.json"), category="tokens")),
                tenant=self.config_manager.get("calendar.microsoft.tenant", "common"),
                timeout=float(self.config_manager.get("calendar.microsoft.timeout_seconds", 10.0)),
            ),
            enabled=microsoft_enabled,
        ))

        self.calendar_service = self.services.register(
            "calendar", CalendarService(
                enabled=calendar_enabled,
                timezone=calendar_timezone,
                providers=calendar_providers,
                user_name=self.user_name,
                provider_state_writer=self._save_calendar_provider_state,
                provider_config_writer=self._save_calendar_provider_config,
            ),
        )
        self.briefing_service.register_provider(CalendarBriefingProvider(self.calendar_service))

        self.email_service = self.services.register(
            "email",
            build_email_service(self.config_manager, self.paths),
        )
        self.briefing_service.register_provider(EmailBriefingProvider(self.email_service))
        self.action_service.register_handler(
            "open_app",
            lambda action: self.application_launcher.launch(
                action.parameters.get("name", ""),
                allow_search_fallback=action.parameters.get("allow_search_fallback", True),
            ),
        )
        self.action_service.approval.set_policy(
            "open_app", PolicyDecision.REQUIRE_APPROVAL,
            "Launching applications requires explicit approval.",
        )

        # Plugin system. Plugins may register services and commands without
        # modifying Orion's core.
        plugin_root = self.config_manager.get("plugins.path", "plugins")
        self.plugin_manager = PluginManager(self, plugin_root)
        self.plugin_manager.load_all()

        # Core systems
        self.ai_provider = AIProviderFactory(self.config_manager).create()
        self.ai_control = self.services.register(
            "ai_control", AIControlService(self.ai_provider, self.config_manager)
        )
        self.brain = Brain(
            ai_provider=self.ai_provider,
            config_manager=self.config_manager,
            profile_manager=self.profile_manager,
            memory=self.session_memory,
            services=self.services,
        )
        self.request_router = self.services.register(
            "request_router", RequestRouterService(
                self.brain, self.weather_service, self.calendar_service, self.email_service
            )
        )
        self.provider_manager = self.services.register(
            "provider_manager", ProviderManager(self, self.config_manager)
        )
        self.ai_routing = self.services.register(
            "ai_routing", AIRoutingService(
                self.config_manager,
                self.provider_manager,
                AIPerformanceStore(self.paths.user_file("ai-routing-stats.json", category="cache")),
            )
        )
        self.brain.routing_service = self.ai_routing
        self.vault = self.services.register(
            "vault", VaultService(self.config_manager, self.provider_manager, self.provider_manager.secrets)
        )
        self.vault.migrate_legacy_store()
        self.image_providers = ImageProviderRegistry()
        self.image_providers.register(OpenAIImageAdapter(
            self.config_manager,
            self.provider_manager.secrets,
        ))
        self.image_service = self.services.register(
            "image",
            ImageService(
                self.config_manager,
                self.image_providers,
                ImageStore(
                    self.paths.images,
                    history_limit=int(self.config_manager.get("image.history_limit", 100)),
                ),
                self.workspace_manager.root,
            ),
        )
        self.action_service.register_handler(
            "image_save",
            lambda action: self.image_service.save(
                action.parameters.get("image_id", ""),
                action.parameters.get("destination", ""),
            ),
        )
        self.action_service.approval.set_policy(
            "image_save", PolicyDecision.REQUIRE_APPROVAL,
            "Copying an external generated image into the workspace requires explicit approval.",
        )
        team_provider_factory = AIProviderFactory(
            self.config_manager, self.provider_manager.secrets
        )
        self.agents = self.services.register(
            "agents",
            AgentManager(
                self.paths.agents,
                self.workspace_manager,
                self.config_manager,
                team_provider_factory,
                provider_manager=self.provider_manager,
                routing_service=self.ai_routing,
            ),
        )
        self.agents.ensure_defaults(built_in_agents(self.config_manager))
        self.agent_team_drafts = self.services.register(
            "agent_team_drafts",
            WorkspaceTeamDraftStore(self.workspace_manager),
        )
        self.execution_engines = self.services.register(
            "execution_engines",
            ExecutionEngineService(self.config_manager, self.application_catalog),
        )
        self.team_roles = self.services.register(
            "team_roles",
            TeamRoleRegistry(
                self.config_manager,
                self.provider_manager,
                self.ai_routing,
                self.execution_engines,
                self.agents,
            ),
        )
        self.team = self.services.register(
            "team",
            TeamOrchestrator(
                self.config_manager,
                TeamTaskStore(self.paths.team_tasks),
                team_provider_factory,
                self.agents,
                self.team_roles,
            ),
        )
        self.command_center = self.services.register(
            "command_center",
            CommandCenterService(
                FileCommandCenterRepository(self.paths.command_center),
                self.agents,
                provider_manager=self.provider_manager,
                routing_service=self.ai_routing,
                workspace_manager=self.workspace_manager,
            ),
        )
        self.command_center.ensure_default_organization()
        self.command_center_jobs = self.services.register(
            "command_center_jobs",
            CommandCenterJobUpdateAdapter(self.command_center),
        )
        self.codex_bridge = self.services.register(
            "codex_bridge",
            CodexBridge(
                self.config_manager,
                self.team.store,
                CodexBridgeStore(self.paths.codex_bridge),
                self.workspace_manager.root,
                workspace_capabilities=self.workspace_manager.capabilities,
                team_roles=self.team_roles,
                provider_factory=team_provider_factory,
            ),
        )
        self.team_application = self.services.register(
            "team_application",
            AiTeamApplicationHandler(self),
        )
        self.command_center_team = self.services.register(
            "command_center_team",
            CommandCenterTeamIntegrationService(
                self.command_center,
                self.team,
                self.agents,
                workspace_manager=self.workspace_manager,
                service_registry=self.services,
                external_state_source=self.codex_bridge,
                execution_engines=self.execution_engines,
                team_application=self.team_application,
            ),
        )
        self.command_center.set_team_integration(self.command_center_team)
        self.capability_registry = self.services.register(
            "capability_registry",
            default_capability_registry(),
        )
        self.goal_engine = self.services.register(
            "goal_engine",
            GoalEngine(
                self.capability_registry,
                workspace_manager=self.workspace_manager,
                project_context=self.project_context,
                command_center=self.command_center,
            ),
        )
        self.goal_application = self.services.register(
            "goal_application",
            GoalApplicationHandler(
                self.goal_engine,
                event_publisher=self.event_publisher,
            ),
        )
        self.goal_proposal_repository = self.services.register(
            "goal_proposal_repository",
            GoalProposalRepository(
                self.paths.goal_proposals,
                forbidden_root=self.paths.install_root,
            ),
        )
        self.goal_proposal_translator = self.services.register(
            "goal_proposal_translator",
            GoalProposalTranslator(),
        )
        self.goal_proposals = self.services.register(
            "goal_proposals",
            GoalProposalService(
                self.goal_proposal_repository,
                self.capability_registry,
                translator=self.goal_proposal_translator,
                team_application=self.team_application,
                workspace_manager=self.workspace_manager,
                project_context=self.project_context,
                command_center=self.command_center,
                default_expiry_hours=int(self.config_manager.get(
                    "goals.proposals.default_expiry_hours",
                    24,
                )),
                max_expiry_hours=int(self.config_manager.get(
                    "goals.proposals.max_expiry_hours",
                    168,
                )),
                event_publisher=self.event_publisher,
            ),
        )
        self.goal_proposal_application = self.services.register(
            "goal_proposal_application",
            GoalProposalApplicationHandler(
                self.goal_engine,
                self.goal_proposals,
                event_publisher=self.event_publisher,
            ),
        )
        self.mission_repository = self.services.register(
            "mission_repository",
            MissionRepository(
                self.paths.missions,
                forbidden_root=self.paths.install_root,
                max_record_bytes=int(self.config_manager.get(
                    "missions.max_record_bytes",
                    1_048_576,
                )),
            ),
        )
        self.missions = self.services.register(
            "missions",
            MissionService(
                self.mission_repository,
                self.goal_proposal_repository,
                self.event_store,
                history_limit=int(self.config_manager.get(
                    "missions.history_limit",
                    1_000,
                )),
            ),
        )
        self.mission_coordination_repository = self.services.register(
            "mission_coordination_repository",
            MissionCoordinationRepository(
                self.paths.missions / "coordination",
                forbidden_root=self.paths.install_root,
                max_record_bytes=int(self.config_manager.get(
                    "missions.coordination_max_record_bytes",
                    65_536,
                )),
                lock_timeout_seconds=float(self.config_manager.get(
                    "missions.coordination_lock_timeout_seconds",
                    2.0,
                )),
            ),
        )
        self.lesson_library = self.services.register(
            "lesson_library",
            LessonLibrary(
                self.paths.lessons,
                forbidden_root=self.paths.install_root,
                max_bytes=int(self.config_manager.get(
                    "lessons.max_record_bytes",
                    262_144,
                )),
            ),
        )
        self.mission_coordinator = self.services.register(
            "mission_coordinator",
            MissionCoordinator(
                self.missions,
                self.team_application,
                self.mission_coordination_repository,
                # The observability application is registered below, so the
                # recorder resolves lazily at resolution time.
                recovery_recorder=lambda kind, target, **kwargs: (
                    self.observability_application.record_recovery(
                        kind, target, **kwargs
                    )
                ),
                lesson_reflector=LessonReflector(self.brain.ask, self.lesson_library),
            ),
        )
        self.mission_application = self.services.register(
            "mission_application",
            MissionApplicationHandler(self.missions, self.mission_coordinator),
        )
        self.observability_application = self.services.register(
            "observability_application",
            ObservabilityApplicationHandler(
                paths=self.paths,
                config_manager=self.config_manager,
                provider_manager=self.provider_manager,
                services=self.services,
                event_store=self.event_store,
                plugin_manager=self.plugin_manager,
            ),
        )

        # Orion Connect unifies communication services behind one center.
        self.connect_service = self.services.register(
            "connect",
            ConnectService(
                self.email_service,
                DiscordWebhookClient(
                    self.vault.store.get("discord"),
                    timeout=float(self.config_manager.get("connect.discord.timeout_seconds", 10.0)),
                ),
                vault=self.vault,
                config_manager=self.config_manager,
                discord_bot_runtime=lambda: self.discord_interface,
                image_service=self.image_service,
            ),
        )
        self.briefing_service.register_provider(ConnectBriefingProvider(self.connect_service))

        # Home Center is initialized after every briefing provider is registered so
        # its snapshots include System, Weather, Calendar, and Connect cards.
        self.home_service = self.services.register(
            "home", HomeService(self, self.briefing_service)
        )

        self.discord_interface = None
        self.server_interface = None
        self.router = CommandRouter(self, interactive_team_approval=True)
        # The console is built lazily (see the console property): its
        # prompt_toolkit session needs a real console screen buffer, and a
        # headless --server process started without one (SSH, a scheduled
        # task) must not die in __init__.
        self._console: Console | None = None

    @property
    def console(self) -> Console:
        """Build the prompt_toolkit console on first use.

        Console construction raises NoConsoleScreenBufferError on Windows
        when the process has no console attached. Server mode never touches
        the console; console mode builds it on first render/prompt, exactly
        as before.
        """
        if self._console is None:
            self._console = Console(self)
        return self._console

    def _save_calendar_provider_state(self, provider_key: str, enabled: bool) -> None:
        self.config_manager.set("calendar.enabled", True)
        self.config_manager.set(f"calendar.{provider_key}.enabled", enabled)
        self.config_manager.save()

    def _save_calendar_provider_config(self, provider_key: str, field: str, value: str) -> None:
        self.config_manager.set(f"calendar.{provider_key}.{field}", value)
        self.config_manager.save()

    def start(self, *, discord: bool = False, server: bool = False):
        """Start Orion: headless server mode or the Companion command loop."""
        if discord:
            self.start_discord_interface()
        if server:
            self.start_server_interface()
            return
        self.console.render_home(self.home_service.build(), developer_mode=self.companion_settings.developer_mode)
        self.command_loop()

    def start_server_interface(self):
        """Start the headless server: HTTP listener, no console, no REPL.

        Blocks the calling thread until shutdown is requested (Ctrl+C
        where signals are delivered, or the server stopping). On
        shutdown the server drains detached work within the configured
        bound and stops; the singleton lock is released by main().
        """
        logger = setup_server_logging(self.paths)
        config = ServerConfig.from_config(self.config_manager)
        # Fail fast before installing signal handlers or binding: an
        # unauthenticated server must never start by accident.
        config.require_startable()
        server = LocalApiServer(self, config, logger=logger)
        self.server_interface = server
        shutdown = threading.Event()

        def _request_shutdown(signum, frame):
            logger.info("shutdown signal received (%s); draining", signum)
            shutdown.set()

        try:
            signal.signal(signal.SIGINT, _request_shutdown)
            signal.signal(signal.SIGTERM, _request_shutdown)
            # Windows only: Ctrl+Break is a second graceful-stop signal.
            # (Cross-process CTRL_C_EVENT injection does not reliably
            # reach a Store-launcher-spawned interpreter, but Ctrl+Break
            # delivery does — verified live 2026-11-20.)
            sigbreak = getattr(signal, "SIGBREAK", None)
            if sigbreak is not None:
                signal.signal(sigbreak, _request_shutdown)
        except (ValueError, OSError, RuntimeError):
            # Not the main thread (tests embed the server), or the
            # platform does not deliver the signal: shutdown still
            # works via the server stopping.
            logger.info("signal handlers unavailable; shutdown via server stop")
        server.start()
        logger.info(
            "Orion server running headless (version %s); "
            "no console render, no REPL",
            self.version,
        )
        try:
            while not shutdown.is_set():
                if not server.started:
                    break
                shutdown.wait(timeout=0.2)
        except KeyboardInterrupt:
            logger.info("shutdown requested (KeyboardInterrupt); draining")
        finally:
            unfinished = server.stop()
            if unfinished:
                logger.warning(
                    "shutdown left %d detached operation(s) unfinished; "
                    "their durable records carry the uncertainty",
                    len(unfinished),
                )
        return server


    def start_discord_interface(self):
        """Start the optional two-way Discord gateway beside the CLI."""
        token = self.vault.store.get("discord_bot")
        owners = self.config_manager.get(
            "connect.discord_bot.owner_user_ids",
            self.config_manager.get("connect.discord_bot.allowed_user_ids", []),
        )
        channels = self.config_manager.get("connect.discord_bot.allowed_channel_ids", [])
        roles = self.config_manager.get("connect.discord_bot.allowed_role_ids", [])
        allow_channel_members = bool(
            self.config_manager.get("connect.discord_bot.allow_channel_members", False)
        )
        interface = DiscordBotInterface(
            self,
            token,
            owners,
            channels,
            roles,
            allow_channel_members,
            image_service=self.image_service,
            image_policy=DiscordImagePolicy.from_values(
                self.config_manager.get("connect.discord_bot.image_generation.enabled", False),
                self.config_manager.get("connect.discord_bot.image_generation.allowed_user_ids", []),
                self.config_manager.get("connect.discord_bot.image_generation.cooldown_seconds", 30),
                self.config_manager.get("connect.discord_bot.image_generation.max_prompt_chars", 1000),
                self.config_manager.get("connect.discord_bot.image_generation.max_upload_bytes", 8388608),
                self.config_manager.get("connect.discord_bot.image_generation.max_concurrent_channels", 2),
            ),
        )
        try:
            interface.start()
        except RuntimeError as exc:
            if "discord.py" not in str(exc):
                print(f"[WARN] Discord interface could not start: {exc}")
                return None
            print("\nDiscord Interface")
            print("-" * 50)
            print("The Discord interface requires the optional package: discord.py")
            try:
                answer = input("Would you like Orion to install it now? [Y/n]: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                answer = "n"
            if answer not in {"", "y", "yes"}:
                print("Discord was not started. Install later with:")
                print(f'  "{sys.executable}" -m pip install -U discord.py')
                return None
            print("Installing discord.py...")
            completed = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-U", "discord.py"],
                check=False,
            )
            if completed.returncode != 0:
                print("[WARN] Installation failed. Orion will continue without Discord.")
                print(f'Try manually: "{sys.executable}" -m pip install -U discord.py')
                return None
            importlib.invalidate_caches()
            print("[OK] discord.py installed.")
            try:
                interface.start()
            except Exception as retry_exc:
                print(f"[WARN] Discord still could not start: {retry_exc}")
                print("Restart Orion and try again.")
                return None
        except Exception as exc:
            print(f"[WARN] Discord interface could not start: {exc}")
            return None
        self.discord_interface = interface
        return interface

    def command_loop(self):
        """Run Orion's interactive command loop with history and completion."""
        running = True
        while running:
            try:
                user_input = self.console.prompt(self.name)
            except (EOFError, KeyboardInterrupt):
                print("\nShutting down Orion.")
                break
            running = self.router.handle(user_input)

    def banner(self):
        """Displays the Orion startup banner."""
        print("=" * 50)
        print(f"{self.name:^50}")
        print("=" * 50)
        print(f"Version : {self.version}")
        print(f"Codename: {self.codename}")
        print()
