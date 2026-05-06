# Two-Level CPU Cache Simulator (L1 + L2)

A Python-based terminal simulator that visualizes memory access patterns across a two-level CPU cache hierarchy. It demonstrates the effects of spatial/temporal locality and the LRU (Least Recently Used) eviction policy. 

Understanding these cache behaviors is essential for writing bare-metal firmware that runs at full speed. A single cache miss on a Cortex-M MCU can cost 10-100x more cycles than a hit.

## Features
* **Two-Level Hierarchy:** Simulates both L1 (fast, small) and L2 (slower, larger) caches.
* **LRU Eviction:** Implements Least Recently Used replacement policy.
* **Live Visualization:** Color-coded terminal UI using `rich` (Green = Hit, Red = Miss, Orange = Eviction).
* **Real-time Analytics:** Tracks L1 and L2 hit rates and eviction counts on the fly.
* **Built-in Benchmarks:** Includes test patterns for forcing 0% (Thrashing) and ~100% (High Locality) L1 hit rates.

## Tech Stack
* **Python 3** (Custom simulation logic)
* **numpy** (Access pattern array generation)
* **rich** (Live terminal UI and layout formatting)

## Installation & Usage

1. **Install dependencies:**
   
```bash
   pip install rich numpy