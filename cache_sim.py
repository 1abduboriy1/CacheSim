import time
import numpy as np
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.panel import Panel
from rich.columns import Columns
from rich.layout import Layout
from rich import box

class LRUCacheLevel:
    def __init__(self, size, name):
        self.size = size
        self.name = name
        self.blocks = []  # Index 0 is LRU, last is MRU
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def access(self, address):
        evicted = None
        if address in self.blocks:
            self.hits += 1
            # Move to MRU position (end of list)
            self.blocks.remove(address)
            self.blocks.append(address)
            return "HIT", None
        else:
            self.misses += 1
            # Cache is full -> Evict LRU (index 0)
            if len(self.blocks) >= self.size:
                evicted = self.blocks.pop(0)
                self.evictions += 1
            self.blocks.append(address)
            return "MISS", evicted

    @property
    def hit_rate(self):
        total = self.hits + self.misses
        return (self.hits / total * 100) if total > 0 else 0.0

def run_simulation(title, access_pattern, l1_size=4, l2_size=8, delay=0.4):
    l1 = LRUCacheLevel(l1_size, "L1")
    l2 = LRUCacheLevel(l2_size, "L2")
    console = Console()

    # Setup the History Table
    history = Table(title=f"Access History: {title}", box=box.ROUNDED)
    history.add_column("Step", justify="right", style="cyan", no_wrap=True)
    history.add_column("Addr", style="magenta")
    history.add_column("L1 Status", justify="center")
    history.add_column("L1 Evicted", justify="center")
    history.add_column("L2 Status", justify="center")
    history.add_column("L2 Evicted", justify="center")

    console.print(f"\n[bold white on blue] STARTING SIMULATION: {title} [/]")
    
    # Live updating display
    with Live(console=console, refresh_per_second=10) as live:
        for step, addr in enumerate(access_pattern):
            # 1. Access L1 Cache
            l1_status, l1_evicted = l1.access(addr)
            l2_status, l2_evicted = "-", None

            # 2. Access L2 Cache ONLY if L1 Misses
            if l1_status == "MISS":
                l2_status, l2_evicted = l2.access(addr)

            # --- Formatting Helpers ---
            def fmt_status(status):
                if status == "HIT": return "[bold green]HIT[/]"
                if status == "MISS": return "[bold red]MISS[/]"
                return status

            def fmt_evict(evicted_addr):
                if evicted_addr is not None: 
                    return f"[bold #FFA500]0x{evicted_addr:02X}[/]" # Orange eviction
                return "-"

            # Add row to history
            history.add_row(
                str(step + 1),
                f"0x{addr:02X}",
                fmt_status(l1_status),
                fmt_evict(l1_evicted),
                fmt_status(l2_status),
                fmt_evict(l2_evicted)
            )

            # Build Real-Time Status Panels
            l1_blocks_str = " ".join([f"0x{b:02X}" for b in l1.blocks]) or "Empty"
            l2_blocks_str = " ".join([f"0x{b:02X}" for b in l2.blocks]) or "Empty"

            l1_panel = Panel(
                f"Hits: {l1.hits} | Misses: {l1.misses} | Evicts: {l1.evictions}\n"
                f"[bold]Hit Rate: {l1.hit_rate:.1f}%[/]\n\n"
                f"Blocks: [cyan]{l1_blocks_str}[/]", 
                title="L1 Cache (Size: 4)", border_style="cyan"
            )
            
            l2_panel = Panel(
                f"Hits: {l2.hits} | Misses: {l2.misses} | Evicts: {l2.evictions}\n"
                f"[bold]Hit Rate: {l2.hit_rate:.1f}%[/]\n\n"
                f"Blocks: [blue]{l2_blocks_str}[/]", 
                title="L2 Cache (Size: 8)", border_style="blue"
            )
            
            # Group layouts and update
            layout = Table.grid(padding=1)
            layout.add_row(Columns([l1_panel, l2_panel]))
            layout.add_row(history)

            live.update(layout)
            time.sleep(delay) # Pause for visual effect

    console.print(f"[bold green]✓ Done.[/] Final L1 Hit Rate: [bold]{l1.hit_rate:.1f}%[/]\n")
    time.sleep(1.5)

if __name__ == "__main__":
    # ---------------------------------------------------------
    # Pattern 1: Cache Thrashing (0% L1 Hit Rate)
    # ---------------------------------------------------------
    # We access 5 distinct blocks repeatedly. L1 size is 4.
    # The LRU block is constantly evicted right before it is needed.
    thrashing_pattern = np.tile(np.arange(5), 3) # [0,1,2,3,4, 0,1,2,3,4, 0,1,2,3,4]
    
    run_simulation(
        title="Cache Thrashing (Target: 0% L1 Hit Rate)", 
        access_pattern=thrashing_pattern
    )

    # ---------------------------------------------------------
    # Pattern 2: Perfect Temporal Locality (~100% L1 Hit Rate)
    # ---------------------------------------------------------
    # We load 4 blocks (compulsory misses), then access them repeatedly.
    # Once the "working set" is loaded, we achieve a 100% hit rate.
    working_set = np.arange(4)
    locality_pattern = np.concatenate((working_set, np.tile(working_set, 3)))
    
    run_simulation(
        title="High Temporal Locality (Target: ~100% L1 Hit Rate Post-Warmup)", 
        access_pattern=locality_pattern
    )