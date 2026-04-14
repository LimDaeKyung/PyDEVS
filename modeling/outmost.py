from SimulationEngine.ClassicDEVS.DEVSCoupledModel import DEVSCoupledModel
from modeling.model.coupled import CoupledModel

class Outmost(DEVSCoupledModel):

    def __init__(self, ID, objConfiguration):
        super().__init__(ID)

        self.objConfiguration = objConfiguration

        # Models

        # Input Ports

        # Output Ports

        # External Input Coupling

        # External Output Coupling

        # Internal Coupling

        # Variables