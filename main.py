"""
LLM Chat Application - Clean Architecture Implementation
Python 3.10+

Main module serves as the Composition Root, responsible for:
- Loading configuration
- Assembling dependencies
- Wiring together all architectural layers
"""

import asyncio
from dotenv import load_dotenv

from infrastructure.config import EnvironmentLLMConfigProvider
from infrastructure.factories import LLMServiceFactory
from infrastructure.logging import ConsoleLogger
from use_cases import ProcessChatUseCase


async def main() -> None:
    """
    Application entry point and Composition Root.

    Implements the Dependency Inversion Principle by creating concrete
    implementations and injecting them into use cases through ports.
    """

    print("=" * 60)
    print("🚀 LLM Chat Application")
    print("   Clean Architecture Implementation")
    print("=" * 60)

    try:
        load_dotenv()

        config_provider = EnvironmentLLMConfigProvider()

        provider_type = config_provider.get_provider_type()
        timeout = config_provider.get_timeout()
        system_prompt = config_provider.get_system_prompt()

        print(f"\n📦 LLM Provider: {provider_type}")
        print(f"⏱️  Timeout: {timeout}s")
        print(f"💬 System Prompt: {system_prompt[:50]}...")

        # Create adapters (implementations of ports)
        llm_service = LLMServiceFactory.create(config_provider)
        usage_logger = ConsoleLogger()

        # Inject dependencies into use case
        use_case = ProcessChatUseCase(
            llm_service=llm_service,
            usage_logger=usage_logger,
            system_prompt=system_prompt
        )

        # Execute business logic
        print("\n" + "=" * 60)
        user_message = "用繁體中文說：Hello! 請用一句話介紹 Clean Architecture。"
        print(f"👤 User:\n{user_message}")
        print("=" * 60)

        print("\n⏳ Processing...\n")

        response = await use_case.execute(user_message)

        print("=" * 60)
        print(f"🤖 Assistant:\n{response}")
        print("=" * 60)
        print("\n✅ Execution completed successfully!")

    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\n💡 Hint: Check your .env file and ensure all required variables are set.")
        return
    except TimeoutError as e:
        print(f"\n⏱️  Timeout Error: {e}")
        print("\n💡 Hint: Try increasing LLM_TIMEOUT in your .env file.")
        return
    except RuntimeError as e:
        print(f"\n❌ Runtime Error: {e}")
        return
    except KeyboardInterrupt:
        print("\n\n⚠️  Application interrupted by user.")
        return
    except Exception as e:
        print(f"\n❌ Unexpected Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    asyncio.run(main())
