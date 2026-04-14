from SimulationEngine.SimulationEngine import SimulationEngine
from SimulationEngine.Utility.Configurator import Configurator
from modeling.outmost import Outmost

objConfiguration = Configurator()

outmost = Outmost(objConfiguration)

engine = SimulationEngine()
engine.setOutmostModel(outmost)
engine.run(
    maxTime=1000,
    ta=-1,
    visualizer=False,
    logFileName='log.txt',
    logGeneral=False,
    logActivateState=False,
    logActivateMessage=False,
    logActivateTA=False,
    logStructure=False,
)