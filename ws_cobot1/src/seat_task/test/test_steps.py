from seat_task.steps import (INSPECT_STAGE_STEP, LOAD_STAGE_STEP, ON_BED_STAGES,
                             STEP_NAMES, UNLOAD_STAGE_STEP)


def test_eleven_steps():
    assert sorted(STEP_NAMES) == list(range(12))


def test_stages_cover_their_steps():
    assert sorted(set(LOAD_STAGE_STEP.values())) == [1, 2, 3]
    assert sorted(set(INSPECT_STAGE_STEP.values())) == [4, 5, 6]
    assert sorted(set(UNLOAD_STAGE_STEP.values())) == [10, 11]
    assert all(s in LOAD_STAGE_STEP for s in ON_BED_STAGES)
