import pytest

from ntu_cool.errors import CourseAmbiguousError, CourseNotFoundError
from ntu_cool.matcher import match_course

COURSES = [
    {"id": 1, "name": "Introduction to Web Programming", "course_code": "CSIE5432"},
    {"id": 2, "name": "資料庫系統", "course_code": "CSIE1234"},
    {"id": 3, "name": "創新設計學院：創新設計", "course_code": "DESIGN101"},
    {"id": 4, "name": "Web 應用程式開發", "course_code": "CSIE7777"},
]


def test_exact_course_code_match():
    assert match_course("CSIE5432", COURSES)["id"] == 1


def test_alias_webapp_matches_intro_web():
    # We want "webapp" to find the web programming course, not 資料庫
    assert match_course("webapp", COURSES)["id"] == 1


def test_partial_chinese_match():
    assert match_course("資料庫", COURSES)["id"] == 2


def test_case_insensitive():
    assert match_course("csie5432", COURSES)["id"] == 1


def test_ambiguous_raises_with_candidates():
    with pytest.raises(CourseAmbiguousError) as info:
        match_course("web", COURSES)
    codes = {c["course_code"] for c in info.value.candidates}
    assert codes == {"CSIE5432", "CSIE7777"}


def test_no_match_raises():
    with pytest.raises(CourseNotFoundError):
        match_course("quantum gravity", COURSES)
