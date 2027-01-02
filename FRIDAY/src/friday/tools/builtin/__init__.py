"""Built-in tools for FRIDAY."""

from friday.tools.ai_universe_client import AIUniverseTool, GetAIUniverseStatusTool
from friday.tools.builtin.action_proposal import ProposeComputerActionTool
from friday.tools.builtin.android_control import (
    AndroidDeviceInfoTool,
    AndroidKeyEventTool,
    AndroidOpenAppTool,
    AndroidSwipeTool,
    AndroidTapTool,
    AndroidTypeTool,
    OpenAndroidAppTool,
    SwipeScreenTool,
    TapScreenTool,
    TypeTextTool as AndroidTypeTextTool,
)
from friday.tools.builtin.phone_control import (
    PhoneCloseAppTool,
    PhoneFindMyPhoneTool,
    PhoneMakeCallTool,
    PhoneMediaControlTool,
    PhoneOpenAppTool,
    PhoneOpenUrlTool,
    PhonePressKeyTool,
    PhoneReadNotificationsTool,
    PhoneScreenshotTool,
    PhoneSendSmsTool,
    PhoneSendWhatsAppTool,
    PhoneSetAlarmTool,
    PhoneSetVolumeTool,
    PhoneStatusTool,
    PhoneSwipeTool,
    PhoneTapTool,
    PhoneTypeTextTool,
)
from friday.tools.builtin.phone_ui_control import (
    PhoneUiDumpTool,
    PhoneUiTaskTool,
)
from friday.tools.builtin.escrcpy_control import (
    EscrcpyAutomationTool,
    EscrcpyLaunchPlanTool,
)
from friday.tools.builtin.lead_gen_tools import LeadGenerateTool
from friday.tools.builtin.local_business_tools import LocalBusinessTool
from friday.tools.builtin.meeting_followup_tools import (
    MeetingFollowUpCreateTool,
    MeetingFollowUpDecideTool,
    MeetingFollowUpListTool,
)
from friday.tools.builtin.browser_tool import BrowserAutomationTool
from friday.tools.builtin.book_translation_tools import BookPageTranslateTool
from friday.tools.builtin.rsvp_tools import RsvpControlTool, RsvpStartTool, RsvpStatusTool
from friday.tools.builtin.signal_brief_tools import GenerateSignalBriefTool
from friday.tools.builtin.fleet_dispatch import FleetDispatchTool
from friday.tools.builtin.fleet_status import FleetStatusTool
from friday.tools.builtin.forge_code_task import ForgeCodeTool
from friday.tools.builtin.intelx_research import IntelXResearchTool
from friday.tools.builtin.job_hunt_tools import (
    JobHuntPrepTool,
    JobHuntScanTool,
    JobHuntShortlistTool,
)
from friday.tools.builtin.stratex_portfolio import StratexPortfolioTool
from friday.tools.builtin.sentinel_security import SentinelSecurityTool
from friday.tools.builtin.futuris_forecast import FuturisForecastTool
from friday.tools.builtin.web_fetch_summarize import WebFetchSummarizeTool
from friday.tools.builtin.vyralx_project import VyralXProjectTool
from friday.tools.builtin.vyralx_render import VyralXRenderTool
from friday.tools.builtin.vyralx_publish import VyralXPublishTool
from friday.tools.builtin.vyralx_script import VyralXScriptTool
from friday.tools.builtin.cortex_web_ops import CortexWebOpsTool
from friday.tools.builtin.memora_memory import MemoraMemoryTool
from friday.tools.builtin.task_status_query import TaskStatusQueryTool
from friday.tools.builtin.calculator import CalculatorTool
from friday.tools.builtin.calendar import GetTodaysEventsTool
from friday.tools.builtin.close_application import CloseApplicationTool
from friday.tools.builtin.dev_tools import (
    CreateGitBranchTool,
    ReadOwnCodebaseTool,
    ReplaceFileContentTool,
    RunTestsTool,
    WriteCodeFileTool,
)
from friday.tools.builtin.dictionary_tool import DictionaryTool
from friday.tools.builtin.email_tools import DraftEmailTool, SendEmailTool
from friday.tools.builtin.gmail_tools import DraftGmailTool, ReadGmailInboxTool, SendGmailTool
from friday.tools.builtin.agentic_inbox_tools import InboxDraftsTool, TriageInboxTool
from friday.tools.builtin.whatsapp_tools import OpenWhatsAppTool, SendWhatsAppMessageTool
from friday.tools.builtin.execute_computer_action import ExecuteComputerActionTool
from friday.tools.builtin.face_auth import EnrollFaceIdentityTool, VerifyFaceIdentityTool
from friday.tools.builtin.file_and_command import ExecuteCommandTool, FileOperationsTool
from friday.tools.builtin.file_listing import FileListingTool
from friday.tools.builtin.file_reader import FileReaderTool
from friday.tools.builtin.followup_tools import (
    FollowUpAddTool,
    FollowUpCompleteTool,
    FollowUpListTool,
)
from friday.tools.builtin.crm_tools import (
    CrmContactAddTool,
    CrmContactGetTool,
    CrmContactListTool,
    CrmDealAddTool,
    CrmDealStageTool,
    CrmFollowupsDueTool,
)
from friday.tools.builtin.git_tools import GitCommitTool, GitPushTool, GitStatusTool
from friday.tools.builtin.workflow_template_tools import (
    WorkflowTemplateListTool,
    WorkflowTemplateRunTool,
)
from friday.tools.builtin.github_tools import (
    CreateGitHubIssueTool,
    ListGitHubIssuesTool,
)
from friday.tools.builtin.goal_loop_tools import (
    GoalLoopStatusTool,
    StartGoalLoopTool,
)
from friday.tools.builtin.errand_tools import (
    ErrandApproveTool,
    ErrandCreateTool,
    ErrandRunTool,
    ErrandStatusTool,
)
from friday.tools.builtin.health_monitor import HealthCheckTool
from friday.tools.builtin.laptop_control import (
    LaptopClickTool,
    LaptopFreefallStatusTool,
    LaptopListDevicesTool,
    LaptopLockTool,
    LaptopMediaKeyTool,
    LaptopMediaStatusTool,
    LaptopOpenAppTool,
    LaptopOpenUrlTool,
    LaptopSearchWebTool,
    LaptopRunCommandTool,
    LaptopScreenshotTool,
    LaptopTypeTextTool,
    SpotifyControlTool,
)
from friday.tools.builtin.laptop_dictation import LaptopDictateTool
from friday.tools.builtin.laptop_pc_care import (
    LaptopHotkeyTool,
    LaptopPcCleanupTool,
    LaptopPcHealthTool,
    LaptopStorageCheckTool,
    LaptopStorageRepairTool,
    LaptopStorageSequencesTool,
)
from friday.tools.builtin.laptop_browser_control import LaptopBrowserTaskTool
from friday.tools.builtin.laptop_screen_vision import LaptopDescribeScreenTool
from friday.tools.builtin.launch_application import LaunchApplicationTool
from friday.tools.builtin.life_calendar import LifeCalendarTool
from friday.tools.builtin.location_maps import LocationMapsTool
from friday.tools.builtin.media_control import MediaControlTool
from friday.tools.builtin.memory_search import MemorySearchTool
from friday.tools.builtin.news import NewsTool
from friday.tools.builtin.open_application import OpenApplicationTool
from friday.tools.builtin.open_website import OpenWebsiteTool
from friday.tools.builtin.os_control import (
    ManageVolumeTool,
    ManageWindowsTool,
    SystemPowerControlTool,
)
from friday.tools.builtin.os_settings import (
    ToggleBluetoothTool,
    ToggleDarkModeTool,
    ToggleWifiTool,
)
from friday.tools.builtin.remember import RememberFactTool
from friday.tools.builtin.self_development import (
    SelfDevelopTool,
    SelfRepairTool,
)
from friday.tools.builtin.task_board import TaskBoardTool
from friday.tools.builtin.screen_ocr import (
    FindOnScreenTool,
    GetActiveAppContextTool,
    ReadActiveWindowTextTool,
    ReadScreenTextTool,
)
from friday.tools.builtin.screen_snapshot import ScreenSnapshotTool
from friday.tools.builtin.skill_tools import ListSkillsTool, RunSkillTool
from friday.tools.builtin.smart_home import ControlLightTool, ControlPlugTool
from friday.tools.builtin.system_control import SystemControlTool
from friday.tools.builtin.system_info import SystemInfoTool
from friday.tools.builtin.system_monitor import GetSystemResourcesTool, KillProcessTool
from friday.tools.builtin.task_management import ManageTasksTool
from friday.tools.builtin.time_date import TimeDateTool
from friday.tools.builtin.type_text import TypeTextTool
from friday.tools.builtin.weather import WeatherTool
from friday.tools.builtin.web_research import (
    FetchWebpageContentTool,
    SynthesizeInformationTool,
)
from friday.tools.builtin.web_tools import FetchWebpageTool, WebSearchTool
from friday.tools.builtin.webapp_knowledge_tool import LookupWebAppTemplateTool
from friday.tools.builtin.wikipedia_tool import WikipediaTool
from friday.tools.builtin.youtube import YouTubeTool
from friday.vision.screen_prediction import ScreenPredictionTool

__all__ = [
    "ListSkillsTool",
    "RunSkillTool",
    "AIUniverseTool",
    "AndroidDeviceInfoTool",
    "AndroidKeyEventTool",
    "AndroidOpenAppTool",
    "AndroidSwipeTool",
    "AndroidTapTool",
    "AndroidTypeTool",
    "AndroidTypeTextTool",
    "OpenAndroidAppTool",
    "PhoneCloseAppTool",
    "PhoneFindMyPhoneTool",
    "PhoneMakeCallTool",
    "PhoneMediaControlTool",
    "PhoneOpenAppTool",
    "PhoneOpenUrlTool",
    "PhonePressKeyTool",
    "PhoneReadNotificationsTool",
    "PhoneScreenshotTool",
    "PhoneSendSmsTool",
    "PhoneSendWhatsAppTool",
    "PhoneSetAlarmTool",
    "PhoneSetVolumeTool",
    "PhoneStatusTool",
    "PhoneSwipeTool",
    "PhoneTapTool",
    "PhoneTypeTextTool",
    "PhoneUiDumpTool",
    "PhoneUiTaskTool",
    "EscrcpyAutomationTool",
    "EscrcpyLaunchPlanTool",
    "LeadGenerateTool",
    "LocalBusinessTool",
    "MeetingFollowUpCreateTool",
    "MeetingFollowUpDecideTool",
    "MeetingFollowUpListTool",
    "SwipeScreenTool",
    "TapScreenTool",
    "BrowserAutomationTool",
    "BookPageTranslateTool",
    "RsvpControlTool",
    "RsvpStartTool",
    "RsvpStatusTool",
    "GenerateSignalBriefTool",
    "CalculatorTool",
    "CloseApplicationTool",
    "ControlLightTool",
    "ControlPlugTool",
    "CrmContactAddTool",
    "CrmContactGetTool",
    "CrmContactListTool",
    "CrmDealAddTool",
    "CrmDealStageTool",
    "CrmFollowupsDueTool",
    "CreateGitBranchTool",
    "CreateGitHubIssueTool",
    "DictionaryTool",
    "DraftEmailTool",
    "DraftGmailTool",
    "EnrollFaceIdentityTool",
    "ExecuteCommandTool",
    "ExecuteComputerActionTool",
    "FetchWebpageContentTool",
    "FetchWebpageTool",
    "FileListingTool",
    "FileOperationsTool",
    "FileReaderTool",
    "FollowUpAddTool",
    "FollowUpCompleteTool",
    "FollowUpListTool",
    "FindOnScreenTool",
    "GetAIUniverseStatusTool",
    "GetActiveAppContextTool",
    "GetSystemResourcesTool",
    "GetTodaysEventsTool",
    "GitCommitTool",
    "GitPushTool",
    "GitStatusTool",
    "GoalLoopStatusTool",
    "StartGoalLoopTool",
    "ErrandApproveTool",
    "ErrandCreateTool",
    "ErrandRunTool",
    "ErrandStatusTool",
    "HealthCheckTool",
    "WorkflowTemplateListTool",
    "WorkflowTemplateRunTool",
    "LifeCalendarTool",
    "KillProcessTool",
    "LaunchApplicationTool",
    "LaptopClickTool",
    "LaptopFreefallStatusTool",
    "LaptopListDevicesTool",
    "LaptopOpenAppTool",
    "LaptopOpenUrlTool",
    "LaptopSearchWebTool",
    "LaptopRunCommandTool",
    "LaptopLockTool",
    "LaptopMediaKeyTool",
    "LaptopMediaStatusTool",
    "SpotifyControlTool",
    "LaptopDescribeScreenTool",
    "LaptopScreenshotTool",
    "LaptopDictateTool",
    "LaptopHotkeyTool",
    "LaptopPcCleanupTool",
    "LaptopPcHealthTool",
    "LaptopStorageCheckTool",
    "LaptopStorageRepairTool",
    "LaptopStorageSequencesTool",
    "LaptopBrowserTaskTool",
    "LaptopTypeTextTool",
    "ListGitHubIssuesTool",
    "LocationMapsTool",
    "LookupWebAppTemplateTool",
    "ManageTasksTool",
    "ManageVolumeTool",
    "ManageWindowsTool",
    "MediaControlTool",
    "MemorySearchTool",
    "NewsTool",
    "OpenApplicationTool",
    "OpenWebsiteTool",
    "OpenWhatsAppTool",
    "ProposeComputerActionTool",
    "ReadActiveWindowTextTool",
    "ReadGmailInboxTool",
    "TriageInboxTool",
    "InboxDraftsTool",
    "ReadOwnCodebaseTool",
    "ReadScreenTextTool",
    "RememberFactTool",
    "ReplaceFileContentTool",
    "RunTestsTool",
    "ScreenPredictionTool",
    "ScreenSnapshotTool",
    "SelfDevelopTool",
    "SelfRepairTool",
    "SendEmailTool",
    "SendGmailTool",
    "SendWhatsAppMessageTool",
    "SynthesizeInformationTool",
    "SystemControlTool",
    "FleetDispatchTool",
    "FleetStatusTool",
    "TaskBoardTool",
    "TaskStatusQueryTool",
    "ForgeCodeTool",
    "IntelXResearchTool",
    "JobHuntPrepTool",
    "JobHuntScanTool",
    "JobHuntShortlistTool",
    "StratexPortfolioTool",
    "SentinelSecurityTool",
    "FuturisForecastTool",
    "WebFetchSummarizeTool",
    "VyralXProjectTool",
    "VyralXRenderTool",
    "VyralXPublishTool",
    "SystemInfoTool",
    "SystemPowerControlTool",
    "TimeDateTool",
    "ToggleBluetoothTool",
    "ToggleDarkModeTool",
    "ToggleWifiTool",
    "TypeTextTool",
    "VerifyFaceIdentityTool",
    "WeatherTool",
    "WebSearchTool",
    "WikipediaTool",
    "WriteCodeFileTool",
    "YouTubeTool",
]

