import Foundation

struct PracticeTopicXP:Decodable {let topicID:String;let xp:Int}
struct PracticeTitleReply:Decodable {let accepted:[String];let practiceTopics:[PracticeTopicXP]}

extension QuizStore {
    /// Includes historical practice, but never online or unfinished games.
    var practiceTitleRuns:[MatchRecord] {
        var seen=Set<String>()
        return history.filter{seen.insert($0.id).inserted && $0.kind=="practice" && $0.rounds.count==7 && $0.pending != true}
    }
    func syncPracticeTitles() async {
        #if DEBUG
        if isUITesting && !testPracticeTitleSync {return}
        #endif
        guard let account=profile?.id else{return}
        if let running=practiceTitleTask {await running.value;return}
        let service=apiURL,key="practiceTitles.v1|"+service+"|"+account
        let running=Task { @MainActor in
            do {
                var accepted=Set(UserDefaults.standard.stringArray(forKey:key) ?? [])
                let pending=practiceTitleRuns.filter{!accepted.contains($0.id)}
                for start in stride(from:0,to:pending.count,by:100) {
                    let batch=Array(pending[start..<min(start+100,pending.count)])
                    let reply:PracticeTitleReply=try await request("practice-titles",body:["runs":batch.map{["id":$0.id,"topicID":$0.topicID,"score":$0.score,"opponentScore":$0.opponentScore] as [String:Any]}])
                    guard apiURL==service,profile?.id==account else{return}
                    let ids=Set(batch.map(\.id))
                    guard Set(reply.accepted)==ids else{throw APIError.message("Practice progress was not fully confirmed. Please refresh your card to retry.")}
                    accepted.formUnion(reply.accepted)
                    UserDefaults.standard.set(Array(accepted),forKey:key)
                    ownCard?.practiceTopics=reply.practiceTopics
                }
                practiceTitleError=nil
            } catch {practiceTitleError="Practice title progress has not synced yet. Refresh your player card when connected to retry."}
        }
        practiceTitleTask=running;await running.value;practiceTitleTask=nil
    }
}
