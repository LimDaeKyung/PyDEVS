from SimulationEngine.ClassicDEVS.DEVSAtomicModel import DEVSAtomicModel

INF = float('inf')

class AtomicModel(DEVSAtomicModel):

    def __init__(self, ID):
        super().__init__(ID)

        # Add state variables
        self.addStateVariable('state', 'WAIT')

        # Add input ports

        # Add output ports

        # Initialize variables

    def funcExternalTransition(self, strPort, event):
        state = self.getStateValue('state')
        if state == 'WAIT':
            pass

    def funcOutput(self):
        pass
    
    def funcInternalTransition(self):
        pass

    def funcTimeAdvance(self):
        pass

    def funcSelect(self):
        pass