#ساخته شده توسط Mr. RaSeD

import os
import sys


def _ensure_dependencies():
    try:
        import requests  
        import rich  
    except ImportError:
        print("Installing dependencies...")
        os.system("pip install requests rich")
        print("Dependencies installed. Please run the program again.")
        sys.exit(1)


_ensure_dependencies()

import time
import json
import random
import requests
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, IntPrompt, Confirm
from rich import box

console = Console()


C_MAIN = "bold bright_blue"
C_ACCENT = "bold bright_cyan"
C_TITLE = "bold bright_white"
C_HEAD = "bold bright_yellow"
C_OK = "bold bright_green"
C_ERR = "bold bright_red"
C_WARN = "bold bright_magenta"
C_LINE = "yellow"


def deep_find(obj, key):
    if isinstance(obj, dict):
        if key in obj and not isinstance(obj[key], (dict, list)):
            return obj[key]
        for value in obj.values():
            found = deep_find(value, key)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = deep_find(value, key)
            if found is not None:
                return found
    return None


class RubikaReporter:
    METHOD_CANDIDATES = ["reportObject", "reportUser", "reportChat", "report"]

    def __init__(self):
        self.session = requests.Session()
        self.report_count = 0
        self.success_count = 0
        self.failed_count = 0
        self.running = False
        self.working_method = None
        self.config_file = "rased_config.json"
        self.proxies_file = "rased_proxies.txt"
        self.accounts_file = "rased_accounts.txt"

        self.default_config = {
            "base_url": "https://messengerg2c4.iranlms.ir/",
            "api_version": "3",
            "report_method": "auto",
            "max_reports_per_account": 10,
            "delay_between_reports": 2,
            "use_proxy": False,
            "random_delay": True,
            "save_logs": True,
            "report_types": [
                "Spam",
                "Scam",
                "Fake",
                "Violence",
                "Adult",
                "Other"
            ],
            "report_descriptions": [
                "Inappropriate content",
                "Unauthorized advertising",
                "Fake account",
                "Violation of rules",
                "Harassment"
            ]
        }

        self.load_config()
        self.setup_headers()

    def setup_headers(self):
        self.headers = {
            "Host": "messengerg2c4.iranlms.ir",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7",
            "Content-Type": "text/plain",
            "Origin": "https://web.rubika.ir",
            "Referer": "https://web.rubika.ir/",
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 10; SM-G975F) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/91.0.4472.120 Mobile Safari/537.36"
            ),
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "cross-site",
            "Connection": "keep-alive"
        }

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
                for key, value in self.default_config.items():
                    self.config.setdefault(key, value)
            except Exception:
                self.config = dict(self.default_config)
                self.save_config()
        else:
            self.config = dict(self.default_config)
            self.save_config()

    def save_config(self):
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    def print_banner(self):
        banner = r"""
██████╗  █████╗ ███████╗███████╗██████╗
██╔══██╗██╔══██╗██╔════╝██╔════╝██╔══██╗
██████╔╝███████║███████╗█████╗  ██║  ██║
██╔══██╗██╔══██║╚════██║██╔══╝  ██║  ██║
██║  ██║██║  ██║███████║███████╗██████╔╝
╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═════╝
"""
        console.print(Text(banner, style=C_MAIN))

        info = Table(show_header=False, box=box.ROUNDED, border_style=C_MAIN)
        info.add_row("Developer", f"[{C_MAIN}]MR. RASED[/]")
        info.add_row("Telegram", f"[{C_ACCENT}]@Mr_RaSeD[/]")
        info.add_row("Channel", f"[{C_MAIN}]Channel_Rased[/]")
        info.add_row("Tool", f"[{C_OK}]REPORTER[/]")

        console.print(Panel(info, title=f"[{C_TITLE}]RASED[/]", border_style=C_MAIN))

    def clear_screen(self):
        os.system("clear" if os.name != "nt" else "cls")

    def create_accounts_file(self):
        with open(self.accounts_file, "w", encoding="utf-8") as f:
            f.write("Put one Rubika auth key per line in this file\n")
            f.write("Each line is a separate account\n\n")
            f.write("your_auth_key_1\n")
            f.write("your_auth_key_2\n")

    def create_proxies_file(self):
        with open(self.proxies_file, "w", encoding="utf-8") as f:
            f.write("Put one proxy per line in this file\n")
            f.write("Format: protocol://user:pass@ip:port\n")
            f.write("Or: protocol://ip:port\n\n")
            f.write("http://ip:port\n")
            f.write("socks5://ip:port\n")

    def read_accounts(self):
        accounts = []

        if not os.path.exists(self.accounts_file):
            self.create_accounts_file()
            return accounts

        try:
            with open(self.accounts_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        accounts.append(line)
        except Exception:
            pass

        return accounts

    def read_proxies(self):
        proxies = []

        if not os.path.exists(self.proxies_file):
            self.create_proxies_file()
            return proxies

        try:
            with open(self.proxies_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        proxies.append(line)
        except Exception:
            pass

        return proxies

    def get_random_proxy(self, proxies_list):
        if not proxies_list:
            return None

        proxy = random.choice(proxies_list)
        return {"http": proxy, "https": proxy}

    def call_api(self, auth, method, data, proxy=None, timeout=12):
        url = self.config["base_url"]

        headers = self.headers.copy()
        headers["Host"] = url.split("//")[-1].split("/")[0]
        if auth:
            headers["auth"] = auth

        payload = {
            "api_version": str(self.config["api_version"]),
            "method": method,
            "data": data
        }
        if auth:
            payload["auth"] = {"auth_type": "Session", "auth_data": auth}

        kwargs = {
            "headers": headers,
            "data": json.dumps(payload),
            "timeout": timeout
        }
        if proxy and self.config["use_proxy"]:
            kwargs["proxies"] = proxy

        try:
            response = self.session.post(url, **kwargs)
            try:
                body = response.json()
            except ValueError:
                return False, f"HTTP {response.status_code}"

            if str(body.get("status", "")).upper() == "OK":
                return True, body
            return False, str(body.get("status", "ERROR"))
        except Exception as e:
            return False, str(e)

    def resolve_target(self, auth, target):
        target = target.strip()

        if len(target) > 2 and target[0] in "ubgc" and target[1] == "0":
            return target

        username = target[1:] if target.startswith("@") else target

        ok, body = self.call_api(auth, "getUserInfo", {"username": username}, timeout=5)
        if ok:
            guid = deep_find(body.get("data", {}), "user_guid")
            if guid:
                return f"u0{guid}"

        ok, body = self.call_api(auth, "getUserInfo", {"user_guid": username}, timeout=5)
        if ok:
            guid = deep_find(body.get("data", {}), "user_guid")
            if guid:
                return f"u0{guid}"

        return target

    def send_report(self, auth, target, report_type, description, proxy=None):
        data = {
            "object_guid": target,
            "report_type": report_type,
            "description": description
        }

        if self.working_method:
            candidates = [self.working_method]
        elif self.config["report_method"] == "auto":
            candidates = list(self.METHOD_CANDIDATES)
        else:
            candidates = [self.config["report_method"]]

        self.report_count += 1
        last_error = "unknown error"

        for method in candidates:
            ok, result = self.call_api(auth, method, data, proxy, timeout=10)
            if ok:
                self.working_method = method
                self.success_count += 1
                return True, method

            last_error = result
            if str(result).upper() in ("INVALID_INPUT", "TOO_MANY_REQUESTS"):
                break

        self.failed_count += 1
        return False, last_error

    def save_log(self, log_data):
        if not self.config["save_logs"]:
            return

        log_file = f"rased_log_{datetime.now().strftime('%Y%m%d')}.txt"
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"[{timestamp}] {log_data}\n")
        except Exception:
            pass

    def start_reporting(self):
        self.clear_screen()
        self.print_banner()

        console.print(f"\n[{C_HEAD}]Start Reporting[/]\n")

        target_input = Prompt.ask(f"[{C_ACCENT}]Target username[/]")
        if not target_input:
            console.print(f"[{C_ERR}]Username cannot be empty[/]")
            time.sleep(1)
            return

        try:
            total_reports = IntPrompt.ask(f"[{C_ACCENT}]Total reports[/]", default=1)
            total_reports = max(1, total_reports)
        except Exception:
            console.print(f"[{C_ERR}]Invalid number[/]")
            time.sleep(1)
            return

        accounts = self.read_accounts()
        if not accounts:
            console.print(f"[{C_ERR}]No accounts found in file[/]")
            time.sleep(1)
            return

        console.print(f"[{C_OK}]OK[/] {len(accounts)} accounts loaded")

        proxies = self.read_proxies() if self.config["use_proxy"] else []

        console.print(f"[{C_ACCENT}]*[/] Resolving target...")
        target = self.resolve_target(accounts[0], target_input)

        summary = Table(box=box.ROUNDED, border_style=C_LINE)
        summary.add_column("Item", style=C_MAIN)
        summary.add_column("Value", style=C_TITLE)
        summary.add_row("Target", target_input)
        summary.add_row("Total reports", str(total_reports))
        summary.add_row("Accounts", str(len(accounts)))
        summary.add_row("Max reports per account", str(self.config["max_reports_per_account"]))
        summary.add_row(
            "Proxy",
            "Enabled" if self.config["use_proxy"] and proxies else "Disabled"
        )

        console.print(Panel(summary, title=f"[{C_OK}]Operation Summary[/]", border_style=C_LINE))

        if not Confirm.ask(f"\n[{C_ERR}]Are you sure[/]", default=True):
            console.print(f"[{C_WARN}]Operation cancelled[/]")
            time.sleep(1)
            return

        self.running = True
        self.report_count = 0
        self.success_count = 0
        self.failed_count = 0
        self.working_method = None

        console.print(f"\n[{C_OK}]Starting reporting...[/]\n")

        try:
            with Progress(
                SpinnerColumn(style=C_ACCENT),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(complete_style=C_OK, finished_style=C_OK, pulse_style=C_ACCENT),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                console=console
            ) as progress:
                task = progress.add_task(f"[{C_ACCENT}]Sending reports...", total=total_reports)

                per_account = max(
                    1,
                    min(
                        self.config["max_reports_per_account"],
                        total_reports // max(1, len(accounts))
                    )
                )

                with ThreadPoolExecutor(max_workers=min(4, len(accounts))) as executor:
                    futures = []

                    for index, auth in enumerate(accounts):
                        if not self.running or self.success_count >= total_reports:
                            break

                        label = f"Account {index + 1}"
                        console.print(f"[{C_ACCENT}]*[/] Starting with {label}")

                        for _ in range(per_account):
                            if not self.running or self.success_count >= total_reports:
                                break

                            report_type = random.choice(self.config["report_types"])
                            description = random.choice(self.config["report_descriptions"])

                            if self.config["random_delay"]:
                                delay = random.uniform(
                                    self.config["delay_between_reports"] * 0.5,
                                    self.config["delay_between_reports"] * 1.5
                                )
                            else:
                                delay = self.config["delay_between_reports"]

                            time.sleep(delay)

                            proxy = self.get_random_proxy(proxies) if proxies else None
                            futures.append(
                                executor.submit(
                                    self.send_report,
                                    auth,
                                    target,
                                    report_type,
                                    description,
                                    proxy
                                )
                            )

                            progress.update(task, advance=1)
                            console.print(
                                f"[{C_HEAD}][{self.report_count}/{total_reports}] "
                                f"{label}: {report_type}[/]"
                            )

                    for future in futures:
                        try:
                            ok, info = future.result()
                            self.save_log(f"{target} {'OK' if ok else 'FAIL'} {info}")
                        except Exception as e:
                            self.save_log(f"{target} FAIL {e}")

            console.print(f"\n[{C_OK}]Done[/]\n")

        except KeyboardInterrupt:
            console.print(f"\n[{C_WARN}]Stopped by user[/]")
            self.running = False

        self.show_statistics()
        Prompt.ask(f"\n[{C_ACCENT}]Press Enter[/]", default="")

    def show_statistics(self):
        stats = Table(box=box.ROUNDED, border_style=C_LINE)
        stats.add_column("Statistics", style=C_MAIN)
        stats.add_column("Count", style=C_TITLE)
        stats.add_row("Total reports sent", str(self.report_count))
        stats.add_row("Failed reports", f"[{C_OK}]{self.success_count}[/]")
        stats.add_row("Successful reports", f"[{C_ERR}]{self.failed_count}[/]")

        if self.report_count > 0:
            rate = (self.success_count / self.report_count) * 100
            color = C_OK if rate > 80 else C_HEAD if rate > 50 else C_ERR
            stats.add_row("Success rate", f"[{color}]{rate:.1f}%[/]")

        console.print(Panel(stats, title=f"[{C_ACCENT}]Final Statistics[/]", border_style=C_LINE))

    def main_menu(self):
        while True:
            self.clear_screen()
            self.print_banner()

            console.print(f"\n[{C_HEAD}]Main Menu:[/]\n")
            menu_table = Table(box=box.ROUNDED, show_header=False, border_style=C_LINE)
            menu_table.add_row(f"[{C_MAIN}]1[/]", "Start Auto Reporting")
            menu_table.add_row(f"[{C_MAIN}]0[/]", "Exit")
            console.print(menu_table)

            choice = Prompt.ask(f"\n[{C_OK}]Select option[/]", choices=["0", "1"])

            if choice == "1":
                self.start_reporting()
            elif choice == "0":
                console.print(f"\n[{C_WARN}]Exiting program...[/]")
                break


def main():
    try:
        reporter = RubikaReporter()
        reporter.main_menu()
    except KeyboardInterrupt:
        console.print(f"\n\n[{C_WARN}]Exiting program...[/]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[{C_ERR}]Unexpected error: {e}[/]")
        input("Press Enter to exit...")


if __name__ == "__main__":
    main()