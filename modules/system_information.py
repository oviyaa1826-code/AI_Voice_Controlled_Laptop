"""System information module reporting OS, CPU, RAM, and disk status."""

import platform


class SystemInformation:
    """Provides concise spoken summaries of hardware and OS health."""

    def get_summary(self) -> str:
        os_name = f"{platform.system()} {platform.release()}"
        try:
            import psutil

            cpu = psutil.cpu_percent(interval=0.2)
            ram = psutil.virtual_memory().percent
            return f"Running {os_name}. CPU usage is {cpu:.0f} percent and memory usage is {ram:.0f} percent."
        except Exception:
            return f"Running {os_name}."
