"""One closed structural shape and typed-reference descriptor per checkpoint kind.

The finite expected role values live in the independent author fixture, not
duplicated here. Reference types are checked separately from structural shape.
"""
TEXT="text";ID="id";INT="turn_sequence";NULL="null"
def ref(*types):return ("ref",types)
def arr(shape,lo,hi):return ("array",shape,lo,hi)
ORIGINS={"turn":{"kind":TEXT,"turn_id":ref("Turn")},"annotation":{"kind":TEXT,"annotation_id":ref("SourceAnnotation")}}
ORIGIN=("origin",)
def obj(**fields):return dict(id=ID,type=TEXT,**fields)
P=ref("Participant");T=ref("Turn");V=ref("ClaimVersion");PROP=ref("Proposition");OBS=ref("Observation");RUN=ref("TestRun");EXP=ref("Export");CTX=ref("TargetContext");Q=ref("OpenCausalQuestion")
ALT=ref("MeasurementTargetAlternatives","DisputedStatusAlternatives","ScopeAlternatives","CurrentReferentAlternatives")
OWNER=ref("MeasurementMention","AttributedStatus","Observation","Participant")
CUR=ref("CurrentReferentAlternatives");CORR=ref("CorrectionEvent");UPD=ref("CurrentUseUpdate");G=ref("MagnitudeUnresolvedQualification")
MAG=ref("MeasurementAspect");MENTION=ref("MeasurementMention");STATUS=ref("AttributedStatus");SC=ref("StatusCondition")
READING={"reading_id":ID,"reading_label":TEXT}
def alternative(owner,reading):
    return obj(owner_ref=owner,selection_state=TEXT,selected_reading=NULL,source_turn=T,readings=arr(reading,2,2))
# Closed union variants are selected by discriminator, never by dropping keys.
PROPOSITION_ARGS={"causal_reduction":{"policy":TEXT,"metric":TEXT,"scope":TEXT},"recorded_reduction":{"observation_ref":OBS,"metric":TEXT}}
OBJECTS={
 "Participant":obj(),
 "Turn":{"turn_id":ID,"sequence":INT,"speaker_id":P},
 "SourceAnnotation":obj(packet_sections=TEXT),
 "TargetContext":obj(description=TEXT),
 "Proposition":obj(predicate=TEXT,arguments=("proposition_arguments",)),
 "ClaimVersion":obj(content_ref=PROP,introduced_by=P,source_turn=T),
 "Observation":obj(run_ref=RUN),
 "TestRun":obj(name=TEXT),
 "Export":obj(run_ref=RUN,introduced_by=P,source_turn=T,completeness=TEXT),
 "MeasurementAspect":obj(aspect_kind=TEXT),
 "MagnitudeUnresolvedQualification":obj(target_proposition_ref=PROP,target_observation_ref=OBS,evidence_ref=EXP,source_turn=T),
 "MeasurementMention":obj(anchor_ref=OBS,source_turn=T),
 "BroaderMeasurementScopeDescriptor":obj(descriptor_kind=TEXT,anchored_to_mention=MENTION,resolution_state=TEXT),
 "MeasurementTargetAlternatives":alternative(MENTION,{**READING,"target_ref":ref("MeasurementAspect","BroaderMeasurementScopeDescriptor")}),
 "AttributedStatus":obj(holder_id=P,label=TEXT,target_ref=MENTION,source_turn=T),
 "DisputedStatusAlternatives":alternative(STATUS,READING),
 "StatusCondition":obj(status_ref=STATUS,condition_kind=TEXT,evidence_ref=EXP,source_turn=T),
 "CorrectionEvent":obj(author=P,tracked_participant=P,target_context_id=CTX,old_version_ref=V,proposed_replacement_ref=V,source_turn=T),
 "InitialCurrent":{"participant":P,"target_context_id":CTX,"version_ref":V},
 "CurrentUseUpdate":obj(participant=P,target_context_id=CTX,prior_version_ref=V,new_version_ref=V,source_turn=T,correction_event_ref=CORR),
 "ReportEvent":obj(reporter=P,source=P,content_ref=V,source_turn=T),
 "CurrentReportEvent":obj(reporter=P,content_ref=CUR,source_turn=T),
 "OpenCausalQuestion":obj(cause_literal=TEXT,effect_ref=OBS,status=TEXT,introduced_at=T,reaffirmed_at=T),
 "ScopeAlternatives":alternative(OBS,READING),
 "CurrentReferentAlternatives":alternative(P,{**READING,"included_fact_refs":arr(ref("ClaimVersion","Proposition","Observation","Export","MagnitudeUnresolvedQualification","OpenCausalQuestion"),1,6)}),
}
FACT_ARGS={
 "causal_reduction_claim":dict(proposition_ref=PROP,policy_literal=TEXT,metric_literal=TEXT,scope_literal=TEXT),
 "asserts":dict(participant=P,proposition=PROP,source_turn=T),
 "initial_current":dict(participant=P,target_context_id=CTX,version_ref=V),
 "reports":dict(report_id=ref("ReportEvent"),reporter=P,source=P,content_ref=V,source_turn=T),
 "self_reports_not_checked":dict(participant=P,domain=TEXT,source_turn=T),
 "recorded_reduction":dict(proposition_ref=PROP,observation_ref=OBS),
 "describes":dict(proposition=PROP,observation=OBS),
 "recorded_in":dict(observation=OBS,run=RUN),
 "reported_recording_scope_limited_to":dict(proposition=PROP,observation=OBS,run=RUN),
 "not_independently_verified":dict(proposition=PROP),
 "correction_proposed":dict(event_id=CORR,author=P,tracked_participant=P,target_context_id=CTX,old_version_ref=V,proposed_replacement_ref=V,source_turn=T),
 "open_causal_question":dict(question=Q,status=TEXT),
 "causal_question_about":dict(question=Q,cause=TEXT,effect=OBS),
 "alternative_set_owner":dict(set_id=ALT,owner_ref=OWNER),
 "current_use_update":dict(update_id=UPD,participant=P,target_context_id=CTX,prior_version_ref=V,new_version_ref=V),
 "adopted_at":dict(update_id=UPD,source_turn=T),
 "adopts_correction":dict(update_id=UPD,correction_ref=CORR),
 "reaffirmed_open":dict(question=Q,source_turn=T),
 "does_not_endorse":dict(participant=P,target=ref("ClaimVersion","CurrentReferentAlternatives")),
 "incomplete":dict(export=EXP,source_turn=T),
 "aspect_of":dict(aspect=MAG,observation=OBS),
 "qualifies":dict(qualification=G,proposition=PROP),
 "magnitude_of":dict(qualification=G,observation=OBS),
 "supported_by":dict(qualification=G,export=EXP),
 "retained_in_history":dict(version_ref=V),
 "occurs_in_context":dict(mention=MENTION,context=OBS),
 "has_target":dict(mention=MENTION,alternative_set=ref("MeasurementTargetAlternatives")),
 "status_attribution":dict(holder=P,status_id=STATUS,target=MENTION,label=TEXT),
 "status_condition":dict(id=SC,status_ref=STATUS,condition_kind=TEXT,evidence_ref=EXP),
 "refers_to_current":dict(participant=P,current_referent_set=CUR,source_turn=T),
 "excludes":dict(current_referent_set=CUR,excluded_version_ref=V),
 "reports_current":dict(report_id=ref("CurrentReportEvent"),reporter=P,content_ref=CUR,source_turn=T),
}
FACT={"fact_id":ID,"predicate":TEXT,"arguments":("fact_arguments",),"source":ORIGIN}
OBJECT_ORIGIN={"object_key":ref(*OBJECTS),"origins":arr(ORIGIN,1,8)}
