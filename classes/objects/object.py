from abc import ABC, abstractmethod

class Object(ABC):
    """Classe abstraite, tous les objets de la scène en héritent."""

    @abstractmethod
    def hit(self, ray, t_min, t_max):
        """Renvoie t si l'objet est touché (entre t_min et t_max), ou None si rien n'est touché"""
        pass

    @abstractmethod
    def getColor(self, hitPoint):
        """Renvoie la couleur de l'objet au point donné"""
        pass

    @abstractmethod
    def getNormal(self, hitPoint):
        """Renvoie la normale de l'objet au point donné"""
        pass
