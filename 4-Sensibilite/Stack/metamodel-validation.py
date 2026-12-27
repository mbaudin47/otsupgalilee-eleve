#!/usr/bin/env python
# coding: utf-8

# Analyse de sensibilité globale par regression - application au cas
# de la déviation verticale de la poutre
#

# # Model definition

# %%
import openturns as ot
import openturns.viewer as otv


# %%
from openturns.usecases import cantilever_beam

cb = cantilever_beam.CantileverBeam()
X = cb.independentDistribution
g = cb.model
g.setOutputDescription(["Y (m)"])

# %%
# Pour pouvoir exploiter au mieux les simulations, nous équipons
# la fonction d'un mécanisme d'historique.
g = ot.MemoizeFunction(g)


# %%
# Enfin, nous définissons le vecteur aléatoire de sortie.

XRV = ot.RandomVector(X)
Y = ot.CompositeRandomVector(g, XRV)
Y.setDescription(["Y (m)"])

# %%
# ## Régression linéaire avec LinearLeastSquares

n = 1000
sampleX = X.getSample(n)
sampleY = g(sampleX)

myLeastSquares = ot.LinearLeastSquares(sampleX, sampleY)
myLeastSquares.run()
responseSurface = myLeastSquares.getResult().getMetaModel()

val = ot.MetaModelValidation(sampleY, responseSurface(sampleX))

graph = val.drawValidation()
view = otv.View(graph)
