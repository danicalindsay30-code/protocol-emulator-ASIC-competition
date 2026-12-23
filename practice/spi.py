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

class SpiTarget:
    def __init__(self, replies):
        self.replies = list(replies)   # bytes to send back, e.g. [0x9F]
        self.received = []             # bytes that arrived on MOSI
        self.prev_cs = 1               # CS idles high
        self.prev_sck = 0              # SCK idles low (mode 0)
        self.miso = 1
        self.reply_byte = 0            # byte being shifted out on MISO
        self.mosi_byte = 0             # byte being shifted in from MOSI
        self.cnt = 0
        self.need_reply = True         # True = next reply byte not loaded yet

    def load_next_reply(self):
        self.reply_byte = self.replies.pop(0) if self.replies else 0xFF
        self.need_reply = False
        self.send_next_bit()           # its bit 7 goes on MISO straight away

    def send_next_bit(self):
        self.miso = (self.reply_byte >> 7) & 1
        self.reply_byte = (self.reply_byte << 1) & 0xFF

    def tick(self, cs, sck, mosi):
        if cs == 0 and self.prev_cs == 1:        # CS fell: transfer starts
            self.cnt = 0
            self.mosi_byte = 0
            if self.need_reply:
                self.load_next_reply()           # bit 7 out BEFORE the first rising edge

        elif cs == 1 and self.prev_cs == 0:      # CS rose: transfer over
            pass

        elif cs == 0:                            # during the transfer
            if sck == 1 and self.prev_sck == 0:  # rising edge: read MOSI
                self.mosi_byte = ((self.mosi_byte << 1) | mosi) & 0xFF
                self.cnt += 1
                if self.cnt == 8:                # full byte arrived
                    self.received.append(self.mosi_byte)
                    self.cnt = 0
                    self.mosi_byte = 0
                    self.need_reply = True
            elif sck == 0 and self.prev_sck == 1:  # falling edge: next bit on MISO
                if self.need_reply:
                    self.load_next_reply()       # byte done: start the next reply
                else:
                    self.send_next_bit()

        self.prev_cs = cs                        # remember for next tick's edge checks
        self.prev_sck = sck
        return self.miso

