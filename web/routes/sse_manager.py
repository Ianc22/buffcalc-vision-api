# web\routes\sse_manager.py

from __future__ import annotations
from typing import TYPE_CHECKING, Any, Generator

if TYPE_CHECKING:
    from visions_geom.pipeline.processing_context import ProcessingContext

import logging

class StreamManager:
    def __init__(self, ctx: ProcessingContext):
        self.ctx = ctx
        self.evt = ctx.evt   # convenience

    def wrap(self, gen: Generator[Any], event_name: str = None):
        return self._wrap_with_phase(gen, event_name)

    # def _wrap_with_phase(self, gen: Generator[Any], event_name: str = None):
    #     # Optional start
    #     if event_name:
    #         yield self.evt.start(event_name)

    #     final = None
    #     try:
    #         for event in gen:
    #             if isinstance(event, dict) and event.get("_final"):
    #                 final = event
    #             else:
    #                 yield event
    #     except StopIteration as e:
    #         final = final or e.value

    #     # Optional end
    #     if event_name:
    #         yield self.evt.end(event_name)

    #     return final

    def _wrap_with_phase(self, gen, event_name=None):
        if event_name:
            yield self.evt.start(event_name)

        final = None

        try:
            while True:
                try:
                    event = next(gen)
                except StopIteration as e:
                    final = final or e.value
                    break

                if isinstance(event, dict) and event.get("_final"):
                    final = event
                else:
                    yield event

        except GeneratorExit as e:
            logging.info('GeneratorExit',e)
        
        finally:
            if event_name:
                yield self.evt.end(event_name)

        return final

# Exception ignored in: <generator object RunExecutor._stream_run at 0x000001848247EA70>
# Traceback (most recent call last):
#   File "C:\Projects\buffcalc-vision-api\visions_geom\pipeline\run_executor.py", line 123, in _stream_run
#     result = yield from ctx.stream.wrap(gen, "first_run")
#              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# RuntimeError: generator ignored GeneratorExit