# ASTU Course Notes: Operating Systems Basics (CSE 3201)

## 1. What is an Operating System?
An Operating System (OS) is system software that acts as an intermediary between computer hardware and the user. Its main goals are to execute user programs, make the computer system convenient to use, and manage hardware resources (CPU, memory, storage, and I/O devices) efficiently.

Common examples include Linux (Ubuntu, Fedora), Microsoft Windows, and macOS.

## 2. Processes and Threads
- **Process**: A program in execution. Each process has its own isolated memory space (address space), program counter, registers, and open files.
- **Thread**: The smallest unit of CPU execution within a process. Threads in the same process share the same code, data, and heap memory, which makes communication faster than between separate processes, though each thread keeps its own stack and registers.

### Process States
A process moves through five standard states during its lifetime:
1. **New**: The process is being created.
2. **Ready**: The process is loaded in main memory and waiting to be assigned to the CPU.
3. **Running**: Instructions of the process are currently being executed by the CPU.
4. **Waiting (Blocked)**: The process is waiting for an event, such as disk I/O completion or user input.
5. **Terminated**: The process has finished execution and its resources are reclaimed by the OS.

## 3. CPU Scheduling Algorithms
CPU scheduling decides which ready process gets the CPU next. Key criteria include maximizing CPU utilization and throughput while minimizing waiting time and turnaround time.

- **First-Come, First-Served (FCFS)**: Processes run in the exact order they arrive in the ready queue. Simple to implement using a FIFO queue, but can suffer from the **convoy effect** when a long CPU-bound process delays shorter ones.
- **Shortest Job Next (SJN) / Shortest Job First (SJF)**: Selects the process with the smallest next CPU burst. It gives the minimum average waiting time for a given set of processes, though predicting future burst lengths is difficult.
- **Round Robin (RR)**: Designed for time-sharing systems. Each process gets a small fixed time slice called a **time quantum** (typically 10 to 100 milliseconds). If a process does not finish within the quantum, it is preempted and placed at the back of the ready queue.

## 4. Memory Management and Virtual Memory
- **Paging**: Divides physical memory into fixed-size blocks called **frames** and logical memory into blocks of the same size called **pages**. This avoids external fragmentation.
- **Virtual Memory**: Allows execution of processes that are not completely in physical RAM by storing inactive pages on disk (swap space). When a program accesses a page not currently in RAM, a **page fault** occurs, and the OS loads the required page from disk into a free frame.

## 5. Deadlocks
A **deadlock** happens when a group of processes are permanently blocked because each process holds a resource and is waiting for another resource held by another process in the group.

Four necessary conditions (Coffman conditions) must all hold simultaneously for a deadlock to occur:
1. **Mutual Exclusion**: At least one resource must be held in a non-shareable mode.
2. **Hold and Wait**: A process is holding at least one resource while waiting to acquire additional resources.
3. **No Preemption**: Resources cannot be forcibly taken away; they must be released voluntarily.
4. **Circular Wait**: A closed chain of processes exists where each process waits for a resource held by the next process in the chain.
