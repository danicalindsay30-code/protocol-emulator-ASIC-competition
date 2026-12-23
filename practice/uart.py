class UartTx:                      # classes are usually Capitalised
    def __init__(self):
        self.frame = []          # was "frame": that name didn't exist yet -> NameError
        self.busy = False        # nothing is being sent at the start
        self.position = 0        # which slot tick() outputs next

    def tick(self):
        if not self.busy:
            return 1             # NEW: idle case, the line sits high
        level = self.frame[self.position]
        self.position += 1
        if self.position == len(self.frame):   # was "== 9" (see below)
            self.busy = False
        return level

    def load_byte(self, byte):
        if self.busy:
            return False         # NEW: still sending, refuse the byte
        self.frame = [0]         # start bit
        for _ in range(8):
            self.frame.append(byte & 1)   # bit 0 first, as a number not a string
            byte = byte >> 1              # next bit moves into position 0
        self.frame.append(1)     # stop bit
        self.position = 0        # NEW: start at the beginning of the new frame
        self.busy = True
        return True

class UartRx:
    def __init__(self):
        self.state = "idle"
        self.data_cnt = 0 #used in data state
        self.byte = 0x00
        self.error = False

    def tick(self,level):
        if self.state == "idle":
            self.data_cnt = 0
            self.byte = 0x00
            if level ==  0:
                self.state = "data"

        elif self.state == "data":
            self.byte |= level << self.data_cnt
            self.data_cnt += 1  
            if self.data_cnt == 8:
                self.state = "stop"

        elif self.state == "stop":
            if level == 1:
                self.state = "idle"
                return self.byte
            else:
                self.state = "idle"
                self.error = True
                return None
   


        
        
        



tx = UartTx()
rx = UartRx()
tx.load_byte(0x41)
for _ in range(15):
    result = rx.tick(tx.tick())    # TX output goes straight into RX
    if result is not None:
        print(hex(result))         # should print 0x41