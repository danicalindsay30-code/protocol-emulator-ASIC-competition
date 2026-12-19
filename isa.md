# Protocol engine: instruction set and programs 
One instruction set, four programs. Every protocol is a program written in the same 10 instructions.

## Registers
| Register | What it holds |
|---|---|
| Out-register | The byte being sent |
| In-register | The byte being received |
| X, Y | Loop counters (Y is for loops inside loops, e.g. bytes containing bits) |

 ## Instruction set (10 kinds)
 
| # | Instruction | Arguments | What it does |
|---|---|---|---|
| 1 | get byte | — | Wait for a byte from the host and put it in the out-register |
| 2 | give byte | — | Hand the in-register's byte to the host |
| 3 | set counter | X or Y, value | Load a loop counter |
| 4 | count down, jump if not 0 | X or Y, label | Loop (a plain `jump to label` is the same instruction with no counter) |
| 5 | set wire | wire, 0 or 1 | Set a wire's level |
| 6 | set mode | wire, output / input / open-drain | Decide how the chip treats that wire |
| 7 | wait | how long | Do nothing for that long |
| 8 | wait for wire | wire, 0 or 1 | Stall until the wire reaches that level |
| 9 | send bit and shift | wire, MSB or LSB | Put the out-register's end bit on a wire, then shift |
| 10 | read wire and shift | wire, MSB or LSB | Read a wire into the in-register, then shift |
