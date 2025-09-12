from garminconnect import Garmin


class ExtendedGarmin(Garmin):
    def set_activity_privacy(self, activity_id, privacy):
        url = f"{self.garmin_connect_activity}/{activity_id}"
        json = {"activityId": activity_id, "accessControlRuleDTO": {"typeKey": privacy}}
        self.connectapi(url, method="PUT", json=json)
