from pyglm import glm

class Ray:
    """Classe qui représente un rayon. Un rayon est caractérisé par une origine et une direction (demi-droite O+tD)
    La direction est normalisée"""
    def __init__(self, origin, direction):
        self.origin = glm.vec3(origin)
        self.direction = glm.normalize(glm.vec3(direction))