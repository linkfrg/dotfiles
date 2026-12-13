import asyncio

from ignis_mpris import MprisService
from ignis_notifications import NotificationService

global NOTIFICATIONS_SERVICE
NOTIFICATIONS_SERVICE = None

global MPRIS_SERVICE
MPRIS_SERVICE = None


async def run(service):
    await service.run()


def get_notification_service() -> NotificationService:
    global NOTIFICATIONS_SERVICE

    if NOTIFICATIONS_SERVICE:
        return NOTIFICATIONS_SERVICE
    else:
        service = NotificationService()
        NOTIFICATIONS_SERVICE = service

        asyncio.create_task(run(service))
        return service


def get_mpris_service() -> MprisService:
    global MPRIS_SERVICE

    if MPRIS_SERVICE:
        return MPRIS_SERVICE
    else:
        service = MprisService()
        MPRIS_SERVICE = service

        asyncio.create_task(run(service))
        return service
