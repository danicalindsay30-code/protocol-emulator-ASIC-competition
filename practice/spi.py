class SpiController:
    def __init__(self):
        self.sck = 0
        self.cs = 1
        self.mosi = 0            # NEW: the level currently on the MOSI wire
        self.state = "idle"
        self.busy = False
        self.cnt = 0
        self.mosi_byte = 0       # byte being sent (was None: can't shift None)
        self.miso_byte = 0       # byte being received

    def send_next_bit(self):
        """Put bit 7 on MOSI, then shift left so the next bit moves up to bit 7."""
        self.mosi = (self.mosi_byte >> 7) & 1
        self.mosi_byte = (self.mosi_byte << 1) & 0xFF

    def tick(self, miso_bit):
        if self.state == "idle":
            if self.busy:                 # a byte was loaded: start the transfer
                self.cs = 0
                self.cnt = 0
                self.miso_byte = 0
                self.send_next_bit()      # bit 7 on MOSI BEFORE the first rising edge
                self.state = "data"

        elif self.state == "data":
            if self.sck == 0:             # rising edge: both sides read
                self.sck = 1
                self.miso_byte = ((self.miso_byte << 1) | miso_bit) & 0xFF
                self.cnt += 1
            else:                         # falling edge: both sides change
                self.sck = 0
                if self.cnt == 8:
                    self.state = "stop"
                else:
                    self.send_next_bit()

        elif self.state == "stop":
            self.cs = 1                   # end the transfer
            self.busy = False
            self.state = "idle"

        return self.cs, self.sck, self.mosi

    def load_byte(self, byte):
        if self.busy:
            return False
        self.mosi_byte = byte
        self.busy = True
        return True