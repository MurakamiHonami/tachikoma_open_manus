from abc import ABC, abstractmethod
from typing import Dict, Optional, Protocol

from app.config import SandboxSettings, config
from app.sandbox.core.sandbox import DockerSandbox


class SandboxFileOperations(Protocol):
    """Protocol for sandbox file operations."""

    async def copy_from(self, container_path: str, local_path: str) -> None:
        """Copies file from container to local."""
        ...

    async def copy_to(self, local_path: str, container_path: str) -> None:
        """Copies file from local to container."""
        ...

    async def read_file(self, path: str) -> str:
        """Reads file content from container."""
        ...

    async def write_file(self, path: str, content: str) -> None:
        """Writes content to file in container."""
        ...


class BaseSandboxClient(ABC):
    """Base sandbox client interface."""

    @abstractmethod
    async def create(
        self,
        config: Optional[SandboxSettings] = None,
        volume_bindings: Optional[Dict[str, str]] = None,
    ) -> None:
        """Creates sandbox."""

    @abstractmethod
    async def run_command(self, command: str, timeout: Optional[int] = None) -> str:
        """Executes command."""

    @abstractmethod
    async def copy_from(self, container_path: str, local_path: str) -> None:
        """Copies file from container."""

    @abstractmethod
    async def copy_to(self, local_path: str, container_path: str) -> None:
        """Copies file to container."""

    @abstractmethod
    async def read_file(self, path: str) -> str:
        """Reads file."""

    @abstractmethod
    async def write_file(self, path: str, content: str) -> None:
        """Writes file."""

    @abstractmethod
    async def cleanup(self) -> None:
        """Cleans up resources."""


class LocalSandboxClient(BaseSandboxClient):
    """Local sandbox client implementation."""

    def __init__(self):
        """Initializes local sandbox client."""
        self.sandbox: Optional[DockerSandbox] = None
        # config.toml から use_sandbox の設定を読み込む
        self.use_sandbox = config.sandbox.use_sandbox

    async def create(
        self,
        config: Optional[SandboxSettings] = None,
        volume_bindings: Optional[Dict[str, str]] = None,
    ) -> None:
        """Creates a sandbox.

        Args:
            config: Sandbox configuration.
            volume_bindings: Volume mappings.

        Raises:
            RuntimeError: If sandbox creation fails.
        """
        if not self.use_sandbox:
            print("⚠️ Sandbox is disabled in configuration")
            return

        try:
            self.sandbox = DockerSandbox(config, volume_bindings)
            await self.sandbox.create()
        except Exception as e:
            print(f"⚠️ Failed to create sandbox: {e}")
            print("⚠️ Continuing without sandbox...")
            self.sandbox = None

    async def run_command(self, command: str, timeout: Optional[int] = None) -> str:
        """Runs command in sandbox.

        Args:
            command: Command to execute.
            timeout: Execution timeout in seconds.

        Returns:
            Command output.

        Raises:
            RuntimeError: If sandbox not initialized.
        """
        if not self.sandbox:
            return f"[Sandbox disabled] Command would execute: {command}"
        return await self.sandbox.run_command(command, timeout)

    async def copy_from(self, container_path: str, local_path: str) -> None:
        """Copies file from container to local."""
        if not self.sandbox:
            print("⚠️ Sandbox not available for file operations")
            return
        await self.sandbox.copy_from(container_path, local_path)

    async def copy_to(self, local_path: str, container_path: str) -> None:
        """Copies file from local to container."""
        if not self.sandbox:
            print("⚠️ Sandbox not available for file operations")
            return
        await self.sandbox.copy_to(local_path, container_path)

    async def read_file(self, path: str) -> str:
        """Reads file from container."""
        if not self.sandbox:
            print("⚠️ Sandbox not available for file operations")
            return ""
        return await self.sandbox.read_file(path)

    async def write_file(self, path: str, content: str) -> None:
        """Writes file to container."""
        if not self.sandbox:
            print("⚠️ Sandbox not available for file operations")
            return
        await self.sandbox.write_file(path, content)

    async def cleanup(self) -> None:
        """Cleans up resources."""
        if self.sandbox:
            try:
                await self.sandbox.cleanup()
            except Exception as e:
                print(f"⚠️ Cleanup error: {e}")
            finally:
                self.sandbox = None


def create_sandbox_client() -> LocalSandboxClient:
    """Creates a sandbox client.

    Returns:
        LocalSandboxClient: Sandbox client instance.
    """
    return LocalSandboxClient()


SANDBOX_CLIENT = create_sandbox_client()
