"""The sound: one thread mixes blocks of 10 ms and writes them to the ring.

The rules of the sound thread:
- It never reads the state, never takes a lock, and never allocates an array in a
  block: its math writes into buffers that its constructor made.
- It does no I/O, and no work that grows with the state.
- It is the only sound thread, and the only thread that writes the ring.
- Its deadline is the whole process's: a thread that holds the interpreter delays it.
  Work that waits runs on another thread; work that holds the interpreter for long
  runs in another process.
- What is Windows comes in by parameter: nothing here imports it.
"""
