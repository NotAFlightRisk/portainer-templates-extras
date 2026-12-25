"""Dockhand reads Portainer's list, so there's nothing more to make for it"""

from stores import portainer

NAME = "Dockhand"
URL = portainer.URL
HOW_TO_ADD = "Templates --> Sources --> Add source"

changeable = portainer.changeable
asks = portainer.asks
guide = portainer.guide


def files(apps):
    return {}
