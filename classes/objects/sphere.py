from classes.objects.object import Object
from pyglm import glm
from math import sqrt

class Sphere(Object):
    """Classe qui représente une sphère, définie par son centre, un rayon et une couleur. 
    Pour le TP3, elle contient aussi l'indice de réfraction (None = pas d'indice), et la capacité de réflexion du matériau."""
    def __init__(self, center, radius, color, refractive_index=None, reflective = False):
        self.center = glm.vec3(center)
        self.radius = radius
        self.color = glm.vec3(color)
        self.refractive_index = refractive_index
        self.reflective = reflective

    def hit(self, ray, t_min, t_max):
        """On détermine t grâce à la résolution d'équations du second degré. 
        L'équation de second degré et delta sont simplifiés car la direction est normalisée (a=1), et b est la moitié du coefficient du CM, donc 2**2 = 4 donc le 4 du discriminant est retiré. (4ac => c)
        On renvoie t s'il est compris entre t_min et t_max, ou None si ce n'est pas le cas (ou que l'équation n'a pas de solution)"""
        oc = ray.origin - self.center
        b = glm.dot(oc, ray.direction)
        c = glm.dot(oc, oc)-self.radius**2
        delta = b**2-c
        if delta < 0:
            return None
        sqrt_delta = sqrt(delta)
        t = -b - sqrt_delta
        if t < t_min or t > t_max:
            t = -b+sqrt_delta
            if t < t_min or t > t_max:
                return None
        return t

    def getColor(self, hitPoint):
        return self.color

    def getNormal(self, hitPoint):
        """Renvoie la normale de l'objet, qui va du centre vers le point, et elle est normalisée"""
        return glm.normalize(hitPoint - self.center)