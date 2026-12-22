package com.quizfolk.android

import org.junit.Assert.*
import org.junit.Test

class PracticeTitlesTest {
    private fun record(id: String, count: Int = 7, pending: Boolean = false, kind: String = "practice"): MatchRecord {
        val q = Question("q", "20", "easy", "Question?", listOf("A", "B", "C", "D"), 0)
        return MatchRecord(id, "20", 1, 140, 0, "Bot", kind, List(count) { Round(q, 0, 1.0, 20, 0) }, pending = pending)
    }
    @Test fun historicalPracticeIsIncludedOnceAndNeverIncludesOnlineOrUnfinishedGames() {
        val old = (0 until 35).map { record("legacy-$it") }
        val selected = practiceTitleRuns(old + listOf(old[0], record("partial", count = 6), record("pending", pending = true), record("online", kind = "bot")))
        assertEquals(35, selected.size)
        assertEquals(9800, selected.sumOf { it.xp })
        assertEquals(10, TopicLevelling.progress(21706 + selected.sumOf { it.xp }).level)
    }
}
