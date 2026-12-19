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

**Open-drain mode:** setting the wire to 1 means "let go" (the pull-up resistor makes it high), and 0 means "pull low". The chip never drives an open-drain wire high. This makes I2C programs look like SPI ones, and it's something PIO doesn't have.
 
## UART transmit
 
```
    set wire TX 1                  ; idle high...
    set mode TX output             ; ...before driving, so no glitch
start:
    get byte
    set counter X 8
    set wire TX 0                  ; start bit
    wait 1 bit
loop:
    send bit, shift LSB, on TX
    wait 1 bit
    count down X, jump to loop if not 0
    set wire TX 1                  ; stop bit
    wait 1 bit
    jump to start
```
 
## UART receive
 
```
    set mode RX input
start:
    wait for wire RX to be 0       ; start bit begins
    set counter X 8
    wait 1.5 bits                  ; to the middle of bit 0
loop:
    read wire RX, shift LSB
    wait 1 bit                     ; middle of the next bit
    count down X, jump to loop if not 0
    give byte
    wait for wire RX to be 1       ; make sure we're in the stop bit
    jump to start
```
 
Why the last `wait for wire RX to be 1` matters: if the chip jumped straight back to `start` while the wire was still low, "wait for RX to be 0" would pass at once and read garbage as a new byte. Waiting for 1 first means only a real falling edge starts the next byte.
 
