package com.quizfolk.android

/** Historical and new completed practice runs; never duplicate online XP. */
fun practiceTitleRuns(history: List<MatchRecord>): List<MatchRecord> = history.distinctBy { it.id }
    .filter { it.kind == "practice" && it.rounds.size == 7 && !it.pending }

fun practiceTitlePayload(runs: List<MatchRecord>) = json("runs" to org.json.JSONArray(runs.map {
    json("id" to it.id, "topicID" to it.topicID, "score" to it.score, "opponentScore" to it.opponentScore)
}))
