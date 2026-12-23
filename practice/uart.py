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
    self.idle = True
    self.data_cnt = 0
    self.byte = []

    def tick(self,level):
        if self.idle:
            return None
        
        
        




tx = Uart()
tx.load_byte(0x41)
print([tx.tick() for _ in range(12)])   # [0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1]