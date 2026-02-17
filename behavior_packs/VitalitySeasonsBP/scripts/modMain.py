# -*- coding: utf-8 -*-
from common.mod import Mod
import server.extraServerApi as serverApi
import client.extraClientApi as clientApi

@Mod.Binding(name="VitalitySeasons", version="1.0.0")
class VitalitySeasonsMod(object):
    def __init__(self):
        pass

    @Mod.InitServer()
    def InitServer(self):
        serverApi.RegisterSystem("VitalitySeasons", "VitalitySeasonsServer", "server.main.VitalitySeasonsServerSystem")

    @Mod.DestroyServer()
    def DestroyServer(self):
        pass

    @Mod.InitClient()
    def InitClient(self):
        clientApi.RegisterSystem("VitalitySeasons", "VitalitySeasonsClient", "client.main.VitalitySeasonsClientSystem")

    @Mod.DestroyClient()
    def DestroyClient(self):
        pass
