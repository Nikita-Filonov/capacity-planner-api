from libs.constants.notification_channel import NotificationChannel
from libs.schema.base import BaseSchema


class PublishSprintCapacityReportRequestSchema(BaseSchema):
    channel: NotificationChannel = NotificationChannel.SLACK
