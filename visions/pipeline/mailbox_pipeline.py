# visions/pipeline/mailbox_pipeline.py

from visions.shared.logger import debug_log


class MailboxPipeline:
    """
    Handles mailbox list screenshots.
    """

    def run(self):
        debug_log("MailboxPipeline → mailbox type detected")
        return {"type": "mailbox"}
