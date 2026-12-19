# src-freezegun
- title: freezegun README
- publisher: freezegun project
- url: https://github.com/spulec/freezegun
- fetched: 2026-12-18
- sha256: c4164a2d1d26ddeaed6434e644ef3038d439f28a3bb4d97ca02aed8d215782be
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'freeze_time(time_to_freeze: Optional[_Fr' in the stored markdown"
- locator: "passage starting 'freeze_time(time_to_freeze: Optional[_Fr' in the stored markdown"
- locator: "passage starting 'freeze_time(time_to_freeze: Optional[_Fr' in the stored markdown"

## Passage 1
- locator: "passage starting 'freeze_time(time_to_freeze: Optional[_Fr' in the stored markdown"

> freeze_time(time_to_freeze: Optional[_Freezable]=None, tz_offset: Union[int, datetime.timedelta]=0, ignore: Optional[List[str]]=None, tick: bool=False, as_arg: bool=False, as_kwarg: str='', auto_tick_seconds: float=0, real_asyncio: bool=False) -> _freeze_time

## Passage 2
- locator: "passage starting '_freeze_time(time_to_freeze_str: Optiona' in the stored markdown"

> _freeze_time(time_to_freeze_str: Optional[_Freezable], tz_offset: Union[int, datetime.timedelta], ignore: List[str], tick: bool, as_arg: bool, as_kwarg: str, auto_tick_seconds: float, real_asyncio: Optional[bool])

## Passage 3
- locator: "passage starting '_freeze_time.tick(delta: Union[datetime.' in the stored markdown"

> _freeze_time.tick(delta: Union[datetime.timedelta, float]=datetime.timedelta(seconds=1)) -> datetime.datetime

## Passage 4
- locator: "passage starting 'FreezeGun is a library that allows your ' in the stored markdown"

> FreezeGun is a library that allows your Python tests to travel through time by mocking the datetime module.

## Passage 5
- locator: "passage starting '_freeze_time.__enter__() -> Union[StepTi' in the stored markdown"

> _freeze_time.__enter__() -> Union[StepTickTimeFactory, TickingDateTimeFactory, FrozenDateTimeFactory]

## Passage 6
- locator: "passage starting '_freeze_time.decorate_coroutine(coroutin' in the stored markdown"

> _freeze_time.decorate_coroutine(coroutine: Callable[P, Awaitable[T]]) -> Callable[P, Awaitable[T]]

## Claim

freezegun freezes time for tests with a decorator or context manager.

## Stop

Nothing about database clocks.
