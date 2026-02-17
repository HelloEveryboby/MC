# -*- coding: utf-8 -*-
import server.extraServerApi as serverApi
import time

ServerSystem = serverApi.GetServerSystemCls()
compFactory = serverApi.GetEngineCompFactory()

# -*- coding: utf-8 -*-
class VitalitySeasonsServerSystem(ServerSystem):
    def __init__(self, namespace, systemName):
        ServerSystem.__init__(self, namespace, systemName)
        self.ListenEvents()
        self.player_vitality = {} # 玩家活力值 (0-100)
        self.player_injuries = {} # playerId: [injury1, injury2]
        self.tick_count = 0
        self.VITALITY_DRAIN_INTERVAL = 200 # Every 10 seconds at 20tps
        self.MAX_VITALITY = 100

        # Season Config
        self.SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
        self.DAYS_PER_SEASON = 7
        self.TICKS_PER_DAY = 24000
        self.TICKS_PER_SEASON = self.DAYS_PER_SEASON * self.TICKS_PER_DAY

    def ListenEvents(self):
        self.ListenForEvent(serverApi.GetEngineNamespace(), serverApi.GetEngineSystemName(), "OnTickServer", self, self.OnTickServer)
        self.ListenForEvent(serverApi.GetEngineNamespace(), serverApi.GetEngineSystemName(), "AddServerPlayerEvent", self, self.OnAddPlayer)
        self.ListenForEvent(serverApi.GetEngineNamespace(), serverApi.GetEngineSystemName(), "PlayerEatFoodServerEvent", self, self.OnPlayerEatFood)
        self.ListenForEvent(serverApi.GetEngineNamespace(), serverApi.GetEngineSystemName(), "ServerBlockInternalTickEvent", self, self.OnBlockTick)
        self.ListenForEvent(serverApi.GetEngineNamespace(), serverApi.GetEngineSystemName(), "ActorHurtServerEvent", self, self.OnActorHurt)
        self.ListenForEvent(serverApi.GetEngineNamespace(), serverApi.GetEngineSystemName(), "PlayerUseItemServerEvent", self, self.OnPlayerUseItem)

    def OnBlockTick(self, data):
        # This event triggers on block random ticks
        season = self.GetCurrentSeason()
        if season == "Winter":
            blockName = data.get("blockName")
            if "wheat" in blockName or "carrot" in blockName or "potato" in blockName:
                x, y, z = data.get("posX"), data.get("posY"), data.get("posZ")
                dimensionId = data.get("dimensionId")
                if not self.IsInsideGreenhouse(dimensionId, (x, y, z)):
                    # Destroy the crop if it's winter and not in greenhouse
                    self.DestroyCrop(dimensionId, (x, y, z))

    def IsInsideGreenhouse(self, dimensionId, pos):
        # Check for glass above
        x, y, z = pos
        comp = compFactory.CreateBlockInfo(serverApi.GetLevelId())

        has_glass = False
        for dy in range(1, 10):
            block = comp.GetBlockNew((x, y + dy, z), dimensionId)
            if block and "glass" in block.get("name", ""):
                has_glass = True
                break

        if not has_glass: return False

        # Check for heat source nearby (e.g. torch, furnace, campfire)
        has_heat = False
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                for dy in range(-1, 2):
                    nb_block = comp.GetBlockNew((x + dx, y + dy, z + dz), dimensionId)
                    name = nb_block.get("name", "").lower()
                    if "torch" in name or "lit_furnace" in name or "campfire" in name or "lava" in name:
                        has_heat = True
                        break
                if has_heat: break
            if has_heat: break

        return has_heat

    def DestroyCrop(self, dimensionId, pos):
        comp = compFactory.CreateBlockInfo(serverApi.GetLevelId())
        comp.SetBlockNew(pos, {"name": "minecraft:air"}, 0, dimensionId)

    def OnAddPlayer(self, data):
        playerId = data.get("playerId")
        if playerId not in self.player_vitality:
            self.player_vitality[playerId] = self.MAX_VITALITY
        if playerId not in self.player_injuries:
            self.player_injuries[playerId] = []

    def OnTickServer(self):
        self.tick_count += 1

        # Vitality Drain
        if self.tick_count % self.VITALITY_DRAIN_INTERVAL == 0:
            for playerId in self.player_vitality.keys():
                drain_amount = 1
                # Laceration causes faster bleeding
                if "Laceration" in self.player_injuries.get(playerId, []):
                    drain_amount += 2
                self.DrainVitality(playerId, drain_amount)

        # Season Check (Every minute or so to be efficient)
        if self.tick_count % 1200 == 0:
            self.UpdateSeasons()

    def GetCurrentSeason(self):
        """获取当前季节"""
        comp = compFactory.CreateTime(serverApi.GetLevelId())
        worldTime = comp.GetTime()
        season_index = (worldTime // self.TICKS_PER_SEASON) % 4
        return self.SEASONS[int(season_index)]

    def UpdateSeasons(self):
        """更新季节并同步到客户端"""
        season = self.GetCurrentSeason()
        # 通知所有客户端当前季节
        self.NotifyToAllClients("UpdateSeasonEvent", {"season": season})

        # 冬季特殊效果：作物检查
        if season == "Winter":
            self.CheckForCropFreezing()

    def CheckForCropFreezing(self):
        # This is expensive, so we only do it for online players' surroundings
        all_players = serverApi.GetPlayerList()
        for playerId in all_players:
            self.ProcessCropsAroundPlayer(playerId)

    def ProcessCropsAroundPlayer(self, playerId):
        # Implementation of crop growth suppression in winter
        # For NetEase PE, we might use a component to detect blocks
        pass

    def OnActorHurt(self, data):
        victimId = data.get("victimId")
        if not serverApi.GetEngineCompFactory().CreatePlayer(victimId):
            return

        cause = data.get("cause")
        if cause == "fall":
            self.AddInjury(victimId, "Fracture")
        elif cause in ["fire", "fire_tick", "lava"]:
            self.AddInjury(victimId, "Burn")
        elif cause in ["entity_attack", "projectile"]:
            self.AddInjury(victimId, "Laceration")

    def AddInjury(self, playerId, injury):
        if playerId not in self.player_injuries:
            self.player_injuries[playerId] = []

        if injury not in self.player_injuries[playerId]:
            self.player_injuries[playerId].append(injury)
            self.NotifyToClient(playerId, "NewInjuryEvent", {"injury": injury})
            # Apply immediate debuff
            self.UpdateInjuryEffects(playerId)

    def UpdateInjuryEffects(self, playerId):
        injuries = self.player_injuries.get(playerId, [])
        comp = compFactory.CreateEffect(playerId)
        if "Fracture" in injuries:
            comp.AddEffect("slowness", 10, 2, False)
        if "Burn" in injuries:
            comp.AddEffect("weakness", 10, 1, False)
        # Laceration effect is handled in DrainVitality

    def OnPlayerUseItem(self, data):
        playerId = data.get("playerId")
        itemName = data.get("itemName")

        if itemName == "vs:bandage" and "Laceration" in self.player_injuries[playerId]:
            self.player_injuries[playerId].remove("Laceration")
            self.NotifyToClient(playerId, "InjuryCuredEvent", {"injury": "Laceration"})
        elif itemName == "vs:splint" and "Fracture" in self.player_injuries[playerId]:
            self.player_injuries[playerId].remove("Fracture")
            self.NotifyToClient(playerId, "InjuryCuredEvent", {"injury": "Fracture"})
        elif itemName == "vs:aloe_cream" and "Burn" in self.player_injuries[playerId]:
            self.player_injuries[playerId].remove("Burn")
            self.NotifyToClient(playerId, "InjuryCuredEvent", {"injury": "Burn"})

    def DrainVitality(self, playerId, amount):
        if playerId not in self.player_vitality:
            return

        # Decrease vitality
        self.player_vitality[playerId] = max(0, self.player_vitality[playerId] - amount)

        # If vitality is 0, take damage
        if self.player_vitality[playerId] <= 0:
            self.ApplyStarvationDamage(playerId)

        # Creative effect: Low blood causes slowness
        if self.player_vitality[playerId] < 30:
            self.ApplyLowBloodDebuff(playerId)

        # Send update to client (for UI)
        self.SyncVitalityToClient(playerId)

    def ApplyLowBloodDebuff(self, playerId):
        comp = compFactory.CreateEffect(playerId)
        # Add slowness for 5 seconds
        comp.AddEffect("slowness", 5, 1, False)

    def ApplyStarvationDamage(self, playerId):
        comp = compFactory.CreateAction(playerId)
        # Apply 1 damage (half heart)
        comp.Hurt(1, "override", None, False)

    def OnPlayerEatFood(self, data):
        playerId = data.get("playerId")
        itemDict = data.get("itemDict")
        # In a real mod, we'd check the nutrition value of the food
        # For simplicity, let's say every food gives 10 vitality
        self.player_vitality[playerId] = min(self.MAX_VITALITY, self.player_vitality[playerId] + 10)
        self.SyncVitalityToClient(playerId)

    def SyncVitalityToClient(self, playerId):
        data = {"vitality": self.player_vitality[playerId]}
        self.NotifyToClient(playerId, "UpdateVitalityEvent", data)

    def Destroy(self):
        pass
