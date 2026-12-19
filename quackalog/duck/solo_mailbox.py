from quackalog.network.mailbox import Mailbox
from quackalog.network.wire import Refused

ALONE = "You're working alone here, so there's nobody to send this to. To join a team, run: duck init"


# The mailbox of someone with no team: it never connects, and to-dos still work.
class SoloMailbox(Mailbox):
    def start(self):
        self.collected.set()

    def people(self):
        return {self.user_id: "me"}

    def send(self, action):
        raise Refused(ALONE)
