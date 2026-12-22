<?php
declare(strict_types=1);

// Offline results are client-reported, cosmetic title progress only. Never use
// this ledger for coins, leagues, online achievements, wins or matchmaking.
function practice_title_schema(PDO $db):void {
    $db->exec('CREATE TABLE IF NOT EXISTS practice_title_runs(player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,run_id TEXT NOT NULL,topic TEXT NOT NULL,score INTEGER NOT NULL,opponent_score INTEGER NOT NULL,xp INTEGER NOT NULL,PRIMARY KEY(player_id,run_id))');
}
function practice_title_topics(PDO $db,string $pid):array {
    return array_map(fn($r)=>['topicID'=>$r['topic'],'xp'=>(int)$r['xp']],sql($db,'SELECT topic,SUM(xp) xp FROM practice_title_runs WHERE player_id=? GROUP BY topic',[$pid])->fetchAll());
}
function title_topic_stats(PDO $db,string $pid,?array $online=null):array {
    $xp=[];foreach($online ?? topic_stats($db,$pid) as $t)$xp[$t['topicID']]=$t['xp'];
    foreach(practice_title_topics($db,$pid) as $t)$xp[$t['topicID']]=($xp[$t['topicID']] ?? 0)+$t['xp'];
    $result=[];foreach($xp as $topic=>$total)$result[]=['topicID'=>(string)$topic,'xp'=>$total]+topic_level_progress($total);
    return $result;
}
function sync_practice_titles(PDO $db,string $pid,array $body):array {
    $runs=$body['runs'] ?? null;$topics=array_column(play_topics(),'id');
    if(!is_array($runs) || !array_is_list($runs) || count($runs)>100)fail('Send at most 100 completed practice games.');
    $validated=[];
    foreach($runs as $r) {
        if(!is_array($r) || !is_string($r['id'] ?? null) || !preg_match('/^[A-Za-z0-9_-]{1,128}$/D',$r['id']) || !is_string($r['topicID'] ?? null) || !in_array($r['topicID'],$topics,true) || !is_int($r['score'] ?? null) || !is_int($r['opponentScore'] ?? null) || $r['score']<0 || $r['score']>160 || $r['opponentScore']<0 || $r['opponentScore']>160)fail('Invalid completed practice game.');
        $validated[]=$r;
    }
    $db->exec('BEGIN IMMEDIATE');
    try {
        foreach($validated as $r) {
            $old=sql($db,'SELECT topic,score,opponent_score FROM practice_title_runs WHERE player_id=? AND run_id=?',[$pid,$r['id']])->fetch();
            if($old && ($old['topic']!==$r['topicID'] || (int)$old['score']!==$r['score'] || (int)$old['opponent_score']!==$r['opponentScore'])) { $db->exec('ROLLBACK');fail('This practice game has already been synced with different results.',409); }
            sql($db,'INSERT OR IGNORE INTO practice_title_runs(player_id,run_id,topic,score,opponent_score,xp) VALUES(?,?,?,?,?,?)',[$pid,$r['id'],$r['topicID'],$r['score'],$r['opponentScore'],earned_xp($r['score'],$r['opponentScore'])]);
        }
        $db->exec('COMMIT');
    } catch(Throwable $error) {if($db->inTransaction())$db->rollBack();throw $error;}
    return ['ok'=>true,'accepted'=>array_column($validated,'id'),'practiceTopics'=>practice_title_topics($db,$pid)];
}
