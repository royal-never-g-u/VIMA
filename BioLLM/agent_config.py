# Agent System Configuration
# controlagentfunctionalityswitchConfiguration

class AgentConfig:
 """AgentsystemConfigurationclass, controlfunctionalityModuleswitch"""

 def __init__(self):
 # Load configuration from config.py (reload each time to get fresh config)
 command_system_enabled = self._load_config_from_file()

 # ==============================================
 # mainfunctionalityswitch (Main Feature Switches)
 # ==============================================

 # isFalseenabledhascommandProcessfunctionality (Master switch for all command processing)
 # This is now controlled by config.py
 self.ENABLE_COMMAND_PROCESSING = command_system_enabled

 # ==============================================
 # basefunctionality - (Basic Functions - Always Keep)
 # ==============================================

 # basefunctionality (Basic chat functionality)
 self.ENABLE_BASIC_CHAT = True

 # functionality (Memory functionality)
 self.ENABLE_MEMORY = True

 # knowledgeLibraryfunctionality (Knowledge base functionality) - also controlled by command system
 self.ENABLE_KNOWLEDGE_BASE = command_system_enabled

 # ==============================================
 # Commandrelatedfunctionalityswitch (Command-related Feature Switches)
 # ==============================================

 # All command-related features are controlled by the main switch from config.py
 # commandProcess (Special commands: download, analyse)
 self.ENABLE_SPECIAL_COMMANDS = command_system_enabled

 # command (Virtual command recognition)
 self.ENABLE_VIRTUAL_COMMANDS = command_system_enabled

 # Analysiscommandmatch (Analysis command matching)
 self.ENABLE_ANALYSIS_COMMANDS = command_system_enabled

 # Agent for Agent functionality (Biological relevance detection)
 self.ENABLE_AGENT_FOR_AGENT = command_system_enabled

 # commandProcess (Regular command processing)
 self.ENABLE_REGULAR_COMMANDS = command_system_enabled

 # ==============================================
 # concreteAgentfunctionalityswitch (Specific Agent Feature Switches)
 # ==============================================

 # coderelatedAgent - CODE_WRITER kept for basic chat even when commands disabled
 self.ENABLE_CODE_WRITER = True # Always enabled for basic chat functionality
 self.ENABLE_CODE_EXPLAINER = command_system_enabled
 self.ENABLE_CODE_DEBUGGER = command_system_enabled
 self.ENABLE_CODE_EXECUTOR = command_system_enabled

 # searchanddownloadtool
 self.ENABLE_SEARCH_TOOL = command_system_enabled
 self.ENABLE_DOWNLOAD_TOOL = command_system_enabled

 # ModelAnalysisrelated
 self.ENABLE_MODEL_ANALYZER = command_system_enabled
 self.ENABLE_LITERATURE_AGENT = command_system_enabled

 # Experimentexecrelated
 self.ENABLE_EXPERIMENT_EXECUTOR = command_system_enabled
 self.ENABLE_TASK_PICK_AGENT = command_system_enabled
 self.ENABLE_NEXT_STEP_AGENT = command_system_enabled
 self.ENABLE_EXPLANATION_AGENT = command_system_enabled

 # status/stateandcan
 self.ENABLE_STATE_MACHINE = command_system_enabled
 self.ENABLE_RESULT_VISUALIZER = command_system_enabled

 # ==============================================
 # debugandlogswitch (Debug and Logging Switches)
 # ==============================================

 # debuginfoOutput
 self.ENABLE_DEBUG_OUTPUT = True

 # commandmatchdebug
 self.ENABLE_COMMAND_DEBUG = True

 # Agentresponsedebug
 self.ENABLE_AGENT_DEBUG = True

 def _load_config_from_file(self):
 """fromconfig.pyFileLoadConfiguration, reReadFile"""
 try:
 import os
 import importlib.util

 # Get the path to config.py
 config_path = os.path.join(os.path.dirname(__file__), 'config.py')

 # Load the module directly from file to bypass import cache
 spec = importlib.util.spec_from_file_location("config", config_path)
 config_module = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(config_module)

 # Get the ENABLE_COMMAND_SYSTEM value
 return getattr(config_module, 'ENABLE_COMMAND_SYSTEM', True)

 except Exception as e:
 print(f"Warning: Failed to load config from file: {e}")
 # Fallback to trying regular import
 try:
 import sys
 # Remove config from cache if it exists
 if 'config' in sys.modules:
 del sys.modules['config']
 from config import ENABLE_COMMAND_SYSTEM
 return ENABLE_COMMAND_SYSTEM
 except ImportError:
 # Final fallback
 return True

 def disable_all_commands(self):
 """disabledhascommandProcessfunctionality, base, , knowledgeLibrary"""
 print("⚠️ commandsystemin config.py Filecontrol")
 print("📝 disabledcommandsystem, pleasemodify BioLLM/config.py File: ")
 print(" ENABLE_COMMAND_SYSTEM = False")
 print("🔄 thenrestartapplyprogram")
 return self

 def enable_all_commands(self):
 """enabledhascommandProcessfunctionality"""
 print("⚠️ commandsystemin config.py Filecontrol")
 print("📝 enabledcommandsystem, pleasemodify BioLLM/config.py File: ")
 print(" ENABLE_COMMAND_SYSTEM = True")
 print("🔄 thenrestartapplyprogram")
 return self

 def get_enabled_commands(self):
 """Getwhileenabledcommandlist"""
 enabled_commands = []

 if not self.ENABLE_COMMAND_PROCESSING:
 return ["base", "functionality"]

 if self.ENABLE_SPECIAL_COMMANDS:
 enabled_commands.extend(["download", "analyse"])

 if self.ENABLE_REGULAR_COMMANDS:
 commands = []
 if self.ENABLE_CODE_WRITER:
 commands.append("generate")
 if self.ENABLE_CODE_EXPLAINER:
 commands.append("explain")
 if self.ENABLE_CODE_DEBUGGER:
 commands.append("debug")
 if self.ENABLE_CODE_EXECUTOR:
 commands.append("execute")
 if self.ENABLE_KNOWLEDGE_BASE:
 commands.append("knowledge")
 if self.ENABLE_LITERATURE_AGENT:
 commands.extend(["literature", "literature_query", "list_literature_kbs"])
 if self.ENABLE_SEARCH_TOOL:
 commands.append("search")
 commands.extend(["update_data", "force_update", "models"])
 enabled_commands.extend(commands)

 return enabled_commands

 def print_status(self):
 """printwhileConfigurationstatus/state"""
 print("\n" + "="*50)
 print("🔧 AgentsystemConfigurationstatus/state")
 print("="*50)
 print("📄 Configuration: BioLLM/config.py")
 print(f"📋 CommandProcessswitch: {'✅ enabled' if self.ENABLE_COMMAND_PROCESSING else '❌ disabled'}")
 print(f"💬 basefunctionality: {'✅ enabled' if self.ENABLE_BASIC_CHAT else '❌ disabled'}")
 print(f"🧠 functionality: {'✅ enabled' if self.ENABLE_MEMORY else '❌ disabled'}")
 print(f"📚 knowledgeLibraryfunctionality: {'✅ enabled' if self.ENABLE_KNOWLEDGE_BASE else '❌ disabled'}")

 if self.ENABLE_COMMAND_PROCESSING:
 print(f"🎯 command: {'✅ enabled' if self.ENABLE_SPECIAL_COMMANDS else '❌ disabled'}")
 print(f"🤖 command: {'✅ enabled' if self.ENABLE_VIRTUAL_COMMANDS else '❌ disabled'}")
 print(f"🔬 Analysiscommand: {'✅ enabled' if self.ENABLE_ANALYSIS_COMMANDS else '❌ disabled'}")
 print(f"🧬 Agent for Agent: {'✅ enabled' if self.ENABLE_AGENT_FOR_AGENT else '❌ disabled'}")
 print(f"⚙️ command: {'✅ enabled' if self.ENABLE_REGULAR_COMMANDS else '❌ disabled'}")

 print(f"\n📝 whilecanfunctionality: {', '.join(self.get_enabled_commands())}")
 print("\n💡 modifyConfiguration, pleaseedit BioLLM/config.py File ENABLE_COMMAND_SYSTEM")
 print("="*50)

 # globalConfiguration
 agent_config = AgentConfig()

 # Function
 def disable_commands():
 """disabledhascommandfunctionalityFunction"""
 agent_config.disable_all_commands()
 return agent_config

 def enable_commands():
 """enabledhascommandfunctionalityFunction"""
 agent_config.enable_all_commands()
 return agent_config

 def get_agent_config():
 """GetagentConfiguration"""
 return agent_config

 def is_command_enabled(command_type):
 """CheckclasscommandisFalseenabled"""
 config = get_agent_config()

 if not config.ENABLE_COMMAND_PROCESSING:
 return False

 command_mapping = {
 'special': config.ENABLE_SPECIAL_COMMANDS,
 'virtual': config.ENABLE_VIRTUAL_COMMANDS,
 'analysis': config.ENABLE_ANALYSIS_COMMANDS,
 'agent_for_agent': config.ENABLE_AGENT_FOR_AGENT,
 'regular': config.ENABLE_REGULAR_COMMANDS,
 'code_writer': config.ENABLE_CODE_WRITER,
 'code_explainer': config.ENABLE_CODE_EXPLAINER,
 'code_debugger': config.ENABLE_CODE_DEBUGGER,
 'code_executor': config.ENABLE_CODE_EXECUTOR,
 'search_tool': config.ENABLE_SEARCH_TOOL,
 'download_tool': config.ENABLE_DOWNLOAD_TOOL,
 'model_analyzer': config.ENABLE_MODEL_ANALYZER,
 'literature_agent': config.ENABLE_LITERATURE_AGENT,
 'experiment_executor': config.ENABLE_EXPERIMENT_EXECUTOR,
 'task_pick_agent': config.ENABLE_TASK_PICK_AGENT,
 'next_step_agent': config.ENABLE_NEXT_STEP_AGENT,
 'explanation_agent': config.ENABLE_EXPLANATION_AGENT,
 'state_machine': config.ENABLE_STATE_MACHINE,
 'result_visualizer': config.ENABLE_RESULT_VISUALIZER,
 }

 return command_mapping.get(command_type, False)

 # environmentVariablesupport
 import os

 def load_config_from_env():
 """fromenvironmentVariableLoadConfiguration"""
 config = get_agent_config()

 # CheckisFalsehasenvironmentVariablesettings
 if os.getenv('BIOLLM_DISABLE_COMMANDS', '').lower() in ['true', '1', 'yes']:
 config.disable_all_commands()
 print("🔒 passenvironmentVariabledisabledhascommandfunctionality")
 elif os.getenv('BIOLLM_ENABLE_COMMANDS', '').lower() in ['true', '1', 'yes']:
 config.enable_all_commands()
 print("🔓 passenvironmentVariableenabledhascommandfunctionality")

 return config

 # inModuleLoadautoCheckenvironmentVariable
 load_config_from_env()
