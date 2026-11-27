"""Decision-level fusion: ranks, membership and separate-scale evidence only.

This layer changes presentation/abstention, never the frozen model scores or alerts.
Agreement is correlated evidence because both heads share the same backbone.
"""
import json
from collections import Counter
from pathlib import Path

NON_WILDLIFE = frozenset({
    "Speech", "Human voice", "Male speech and man speaking", "Female speech and woman speaking",
    "Child speech and kid speaking", "Conversation", "Chatter", "Music", "Singing", "Siren",
    "Engine", "Engine starting", "Vehicle", "Motor vehicle (road)", "Car", "Car passing by",
    "Traffic noise and roadway noise", "Vehicle horn and car horn and honking", "Mechanisms",
    "Rain", "Water", "Wind", "Waves and surf", "Thunder", "Thunderstorm", "Stream",
})


class UnifiedDecision:
    def __init__(self, focal_names, native_names, policy=None):
        self.focal_names = set(focal_names)
        self.native_names = set(native_names)
        self.policy = policy or json.loads(Path(__file__).with_name("unified_policy.json").read_text())

    def apply(self, windows):
        p = self.policy
        leaders = Counter(w["exploration"]["candidates"][0]["scientific"] for w in windows if w["exploration"]["candidates"])
        aggregated = {}
        decisions = []
        for i,w in enumerate(windows):
            x=w["exploration"]; native=x["candidates"]; focal=w["focal"]
            audible=bool(native)
            event=x["sound_events"][0]["common"] if x["sound_events"] else None
            noise=event in NON_WILDLIFE
            native_rank={s["scientific"]:j+1 for j,s in enumerate(native)}
            focal_rank={s["scientific"]:j+1 for j,s in enumerate(focal)}
            alerts={s["scientific"]:s for s in w["detections"]}
            pool={s["scientific"]:s for s in native[:5]}
            for s in focal[:3]+w["detections"]: pool.setdefault(s["scientific"],s)
            suggested=None; reason="No audible signal." if not audible else "Insufficient or conflicting evidence; no primary identification asserted."
            if audible:
                lead=native[0]["scientific"]
                agreement=focal[0]["scientific"]==lead
                strong=x["uncertainty"]["native_margin"] >= p["native_margin"]
                fm=x["uncertainty"]["focal_margin"] >= p["focal_margin"]
                if noise:
                    reason="The leading sound context is speech, weather or mechanical noise; species suggestions are withheld."
                elif lead in self.focal_names and agreement and strong and fm:
                    suggested=lead; reason="Both classifiers agree and meet their separate margin checks. This is corroborated evidence, not a calibrated presence probability."
                elif lead not in self.focal_names and strong and leaders[lead] >= p["outside_min_windows"]:
                    suggested=lead; reason="The species is outside the specialized taxonomy. Native evidence is separated from alternatives and repeats across windows; identification remains tentative."
                elif lead in self.focal_names and not agreement:
                    reason="The classifiers disagree on a species they both cover; primary identification is withheld."
                elif lead not in self.focal_names:
                    reason="The leading species is outside the specialized taxonomy; independent temporal support or margin evidence is insufficient."
            candidates=[]
            if audible:
                for scientific,s in pool.items():
                    nr=native_rank.get(scientific); fr=focal_rank.get(scientific)
                    threshold=scientific in alerts
                    corroborated=nr==1 and fr==1
                    evidence=[]
                    if threshold: evidence.append("Existing class-specific historical alert threshold crossed; field precision is not established.")
                    if corroborated: evidence.append("Both classifiers rank this species first; their shared backbone makes this correlated evidence.")
                    if scientific not in self.focal_names: evidence.append("Outside the specialized focal taxonomy; its forced alternative cannot disprove this species.")
                    if leaders[scientific]>1: evidence.append(f"Native first choice in {leaders[scientific]} windows.")
                    if noise:evidence.append("Speech/weather/mechanical context: review required.")
                    # Preserve every historical alert, but do not silently turn disagreement into a validated detection.
                    reliability=("historical_alert" if threshold else "agreement" if scientific==suggested and corroborated else "tentative" if scientific==suggested else "exploratory")
                    item=dict(id="taxon:"+scientific,scientific=scientific,common=s.get("common",""),
                              reliability=reliability,review_required=bool(noise or (threshold and (nr is None or nr>5))),
                              evidence=evidence,sources=[label for label,yes in [("native",nr is not None),("specialized",fr is not None),("historical_threshold",threshold)] if yes],
                              native_index=s.get("index"),native_rank=nr,specialized_rank=fr,
                              historical_percentile=alerts[scientific]["percentile"] if threshold else None,
                              first_window=i,window_indices=[i],intervals=[dict(start=w["start"],end=w["end"])],
                              alert_window_indices=[i] if threshold else [],alert_intervals=[dict(start=w["start"],end=w["end"])] if threshold else [])
                    candidates.append(item)
            def order(s):
                # Discrete evidence tiers and within-model ranks; never average logits/scores/percentiles.
                tier=0 if s["scientific"]==suggested else 1 if s["reliability"]=="historical_alert" else 2 if s["native_rank"]==1 else 3
                return (tier,s["native_rank"] or 999,s["specialized_rank"] or 999,s["scientific"])
            candidates.sort(key=order)
            primary=next((s for s in candidates if s["scientific"]==suggested),None)
            decision=dict(primary=primary,abstained=primary is None,reason=reason,sound_context=event,
                          historically_supported_alerts=[s for s in candidates if s["reliability"]=="historical_alert"],candidates=candidates)
            decisions.append(decision)
            for s in candidates:
                key=s["scientific"]
                if key not in aggregated:
                    aggregated[key]=dict(s,window_indices=[],intervals=[],alert_window_indices=[],alert_intervals=[],evidence=list(s["evidence"]),sources=list(s["sources"]))
                a=aggregated[key]; a["window_indices"].append(i);a["intervals"].append(dict(start=w["start"],end=w["end"]))
                a["alert_window_indices"].extend(s["alert_window_indices"]);a["alert_intervals"].extend(s["alert_intervals"])
                if s["historical_percentile"] is not None:a["historical_percentile"]=s["historical_percentile"]
                for field in ["evidence","sources"]:
                    a[field]=list(dict.fromkeys(a[field]+s[field]))
                tiers={"historical_alert":0,"agreement":1,"tentative":2,"exploratory":3}
                if tiers[s["reliability"]]<tiers[a["reliability"]]:a["reliability"]=s["reliability"]
                a["review_required"]=a["review_required"] or s["review_required"]
        votes=Counter(d["primary"]["scientific"] for d in decisions if d["primary"])
        ranked=sorted(aggregated.values(),key=lambda s:(-votes[s["scientific"]],s["reliability"]!="historical_alert",-len(s["window_indices"]),s["native_rank"] or 999,s["scientific"]))
        winner=votes.most_common()
        # A recording with tied species suggestions has multiple potential callers, not one forced winner.
        primary=next((s for s in ranked if winner and s["scientific"]==winner[0][0]),None) if not (len(winner)>1 and winner[0][1]==winner[1][1]) else None
        reasons=next((d["reason"] for d in decisions if primary and d["primary"] and d["primary"]["scientific"]==primary["scientific"]),"No reliable recording-level primary. Inspect potential callers and the timeline; no species is asserted.")
        if primary:
            first=next(i for i,d in enumerate(decisions) if d["primary"] and d["primary"]["scientific"]==primary["scientific"])
            primary=dict(primary,first_window=first,support_windows=votes[primary["scientific"]],total_windows=len(windows))
        for s in ranked:
            if s["alert_window_indices"]:s["first_window"]=s["alert_window_indices"][0]
        return dict(policy_version=p["version"],primary=primary,abstained=primary is None,reason=reasons,
                    historically_supported_alerts=[s for s in ranked if s["reliability"]=="historical_alert"],
                    candidates=ranked[:20],windows=decisions,
                    decision_coverage=sum(not d["abstained"] for d in decisions)/max(1,len(decisions)),
                    interpretation="Automatic suggestions, not certainty. Historical alerts keep their original thresholds. Exploratory ranks are not detections; abstention is not proof of absence.")
