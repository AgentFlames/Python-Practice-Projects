import numpy as np

TeamIDs = np.arange(1, 21 )

rng = np.random.default_rng()
attack = np.round(rng.uniform(0.5, 1.5, size=20))
defence = np.round(rng.uniform(0.5,1.5,size=20))

