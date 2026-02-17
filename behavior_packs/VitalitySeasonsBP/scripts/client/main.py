# -*- coding: utf-8 -*-
import client.extraClientApi as clientApi
ClientSystem = clientApi.GetClientSystemCls()

class VitalitySeasonsClientSystem(ClientSystem):
    def __init__(self, namespace, systemName):
        ClientSystem.__init__(self, namespace, systemName)
        self.ListenEvents()
        self.vitality = 100

    def ListenEvents(self):
        self.ListenForEvent("VitalitySeasons", "VitalitySeasonsServer", "UpdateVitalityEvent", self, self.OnUpdateVitality)

    def OnUpdateVitality(self, data):
        self.vitality = data.get("vitality")
        # Here we would update the UI
        print "Client Vitality Updated: ", self.vitality

    def Destroy(self):
        pass
