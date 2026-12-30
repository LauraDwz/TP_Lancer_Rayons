from classes.objects.object import Object
from pyglm import glm


class Plane(Object):
    """Représente un plan. Un plan est défini par un point, une normale (normalisée) et une couleur.
    Pour le TP3, contient les attributs refractive index qui désigne l'indice de réfraction (None = pas d'indice), 
    et reflective est la capacité de reflexion du matériau. """
    def __init__(self, point, normal, color, refractive_index = None, reflective = False):
        self.point = glm.vec3(point)
        self.normal = glm.normalize(glm.vec3(normal))
        self.color = glm.vec3(color)
        self.refractive_index = refractive_index
        self.reflective = reflective
        a = self.point
        self.D = glm.dot(a, self.normal)        

    def hit(self, ray, t_min, t_max):
        """On calcule t grâce aux équations de l'énoncé. Si d.n=0, il n'y a pas d'intersection. 
        On remplace x par o+td dans l'équation du plan (x.n - D = 0), ce qui donne t = (D - o.n) / (d.n).
        Si t est compris entre t_min et t_max, on le renvoie, sinon on renvoie None."""
        o = ray.origin
        d = ray.direction
        n = self.normal
        D = self.D
        d_dot_n = glm.dot(d, n)
        if d_dot_n == 0:
            return None
        t = (D - glm.dot(o, n)) / d_dot_n
        if t < t_min or t > t_max:
            return None
        return t

    def getColor(self, hitPoint):
        return self.color

    def getNormal(self, hitPoint):
        """Renvoie la normale du plan, qui est la même pour tous les points du plan"""
        return self.normal