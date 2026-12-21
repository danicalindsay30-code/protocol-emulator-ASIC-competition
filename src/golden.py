class Chip:
    def set_wire(self, wire, level):
        self.wires[wire] = level

    def set_mode(self, wire, output, input, open_drain)

    def step(self):
        name, *args = self.program[self.pc]
        getattr(self, name)(*args)   # ("set_wire", "TX", 1) -> self.set_wire("TX", 1)

    def getByte(self,byte):
        register =  byte
    def setCounter(self,which, value):
        if which == "X":
            self.x = value
        else: 
            self.y = value

    def countDown(self,label,count, limit):
  



