import leveling


class TestXpForRating:
    def test_fresh_card_straight_to_mastered(self):
        assert leveling.xp_for_rating("Unfamiliar", "Mastered") == 22

    def test_fresh_card_to_okay(self):
        assert leveling.xp_for_rating("Unfamiliar", "Okay") == 12

    def test_small_improvement(self):
        assert leveling.xp_for_rating("Familiar", "Mastered") == 7

    def test_no_improvement_gives_base_only(self):
        assert leveling.xp_for_rating("Mastered", "Mastered") == 2

    def test_regression_clamps_to_base(self):
        assert leveling.xp_for_rating("Familiar", "Forgotten") == 2

    def test_unknown_old_rating_treated_as_rung_zero(self):
        assert leveling.xp_for_rating("junk", "Okay") == 12

    def test_none_old_rating_treated_as_rung_zero(self):
        assert leveling.xp_for_rating(None, "Okay") == 12


class TestLevelForXp:
    def test_boundaries(self):
        assert leveling.level_for_xp(0) == 1
        assert leveling.level_for_xp(49) == 1
        assert leveling.level_for_xp(50) == 2       # 25*2*1
        assert leveling.level_for_xp(149) == 2
        assert leveling.level_for_xp(150) == 3      # 25*3*2
        assert leveling.level_for_xp(299) == 3
        assert leveling.level_for_xp(300) == 4      # 25*4*3
        assert leveling.level_for_xp(499) == 4
        assert leveling.level_for_xp(500) == 5      # 25*5*4
        assert leveling.level_for_xp(2249) == 9
        assert leveling.level_for_xp(2250) == 10    # 25*10*9

    def test_negative_xp_floors_at_level_one(self):
        assert leveling.level_for_xp(-100) == 1

    def test_monotonic_non_decreasing(self):
        prev = 1
        for xp in range(0, 5000):
            level = leveling.level_for_xp(xp)
            assert level >= prev
            prev = level

    def test_round_trips_with_threshold(self):
        for n in range(1, 31):
            assert leveling.level_for_xp(leveling.xp_to_reach_level(n)) == n
            if n >= 2:
                assert leveling.level_for_xp(leveling.xp_to_reach_level(n) - 1) == n - 1


class TestLevelProgress:
    def test_zero_xp(self):
        assert leveling.level_progress(0) == {
            "xp": 0, "level": 1, "xp_into_level": 0,
            "xp_for_next_level": 50, "next_level_xp": 50,
        }

    def test_mid_level(self):
        assert leveling.level_progress(75) == {
            "xp": 75, "level": 2, "xp_into_level": 25,
            "xp_for_next_level": 100, "next_level_xp": 150,
        }

    def test_exact_level_boundary(self):
        p = leveling.level_progress(50)
        assert p["level"] == 2
        assert p["xp_into_level"] == 0
        assert p["next_level_xp"] == 150

    def test_progress_is_consistent_with_thresholds(self):
        for xp in range(0, 3000, 7):
            p = leveling.level_progress(xp)
            assert 0 <= p["xp_into_level"] < p["xp_for_next_level"]
            assert p["next_level_xp"] == leveling.xp_to_reach_level(p["level"] + 1)


class TestDeckMasteryFraction:
    def test_empty_deck(self):
        assert leveling.deck_mastery_fraction([]) == 0.0

    def test_all_mastered(self):
        assert leveling.deck_mastery_fraction(["Mastered"] * 4) == 1.0

    def test_all_unfamiliar(self):
        assert leveling.deck_mastery_fraction(["Unfamiliar"] * 3) == 0.0

    def test_mixed(self):
        assert leveling.deck_mastery_fraction(["Okay", "Mastered"]) == 0.75


class TestXpForSessionCompletion:
    def test_zero_mastery(self):
        assert leveling.xp_for_session_completion(0.0) == 15

    def test_full_mastery(self):
        assert leveling.xp_for_session_completion(1.0) == 50

    def test_half_mastery(self):
        assert leveling.xp_for_session_completion(0.5) == 33
