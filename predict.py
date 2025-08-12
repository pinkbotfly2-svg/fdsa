# Arda Mavi
import numpy as np
from PIL import Image

def predict(model, X):
    X = np.array(Image.fromarray(X).resize((150, 150))).astype('float32')/255.
    Y = model.predict(X.reshape(1,150,150,3))
    return Y
