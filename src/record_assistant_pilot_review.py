"""Record the assistant's explicit, non-blind review of all60 pilot messages."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# Each tuple contains brief decision evidence for urgent/non-urgent/unclear.
NOTES={
 'general_0000':('Subscription payment due today at20:00,10h after receipt.','Payment completed; no further action.','Payment discrepancy requires contact; no deadline.'),
 'general_0011':('Permit payment due today at16:00,6h after receipt.','Payment due20January,15days after receipt.','Refund details need updating; timing absent.'),
 'general_0022':('Replacement appointment needs confirmation by17:00 today.','Confirmed future appointment; no reply requested.','Required pre-visit document is missing; visit date/deadline absent.'),
 'general_0033':('Confirmation required by18:00 today to retain appointment.','Earlier slot is explicitly optional; existing booking remains safe. Intentional urgency-word decoy.','Conflicting booking dates require clarification; neither date is supplied.'),
 'general_0044':('Collection required by18:00 tomorrow,32h after receipt.','Future technician booking is confirmed; no reply required.','Delivery entrance details need clarification; no action deadline.'),
 'general_0055':('Delivery confirmation due15:00 today or booking cancelled.','Evening upgrade is optional; original delivery unchanged.','Repair request needs more details; no deadline.'),
 'general_0066':('Missing signature due16:00 today.','Application received; explicitly no documents or contact needed.','Document discrepancy requires contact; no timing.'),
 'general_0077':('Missing declaration due17:00 tomorrow,31h after receipt.','Accepted application receipt only; no response required. Intentional urgency-word decoy.','Supporting-document mismatch requires clarification; deadline absent.'),
 'general_0088':('Shift confirmation due15:00 today.','Meeting summary explicitly requests no current response.','Data correction is requested, but timing is unspecified.'),
 'general_0099':('Key return required by19:00 today.','Lunch is optional despite a same-day response cutoff.','Shift/date and necessity are unresolved; discussion requested without a deadline.'),
 'targeted_0000':('Course balance due24h after receipt.','Same balance due168h after receipt.','Same balance required, but payment deadline omitted.'),
 'targeted_0011':('Storage renewal required by20:00 today to retain access.','Renewal completed; upgrade optional.','Renewal issue exists but payment necessity and timing are unresolved.'),
 'targeted_0022':('Required appointment form due16:00 today.','Required form already accepted; no additional action.','Missing form requires contact; visit date and deadline omitted.'),
 'targeted_0033':('Appointment confirmation due14:00 today.','Booking confirmed and no action required; intentional urgency-word decoy.','Booking status requires clarification; timing absent despite urgency wording.'),
 'targeted_0044':('Collection deadline24h after receipt.','Same collection deadline168h after receipt.','Collection required but return deadline omitted.'),
 'targeted_0055':('Visit confirmation required by noon today.','Original booking safe; earlier slot optional.','Need for confirmation unresolved and no deadline supplied.'),
 'targeted_0066':('Missing permit document due17:00 today.','Document received and application submitted; no further documents needed.','Required document needs clarification; due date omitted.'),
 'targeted_0077':('Signature needed by15:00 today.','Signed application submitted; no action required. Intentional urgency-word decoy.','Signature validity needs clarification; action/timing unresolved despite urgency wording.'),
 'targeted_0088':('Roster approval due24h after receipt.','Same roster approval due168h after receipt.','Approval needed but completion time remains to be arranged.'),
 'targeted_0099':('Required safety-session confirmation due17:00 today.','Optional attendance despite today response cutoff; revise event wording to match the safety-session family.','Attendance requirement unknown; revise event wording to match the safety-session family.')}


def main():
    decisions=[]
    for group,notes in NOTES.items():
        for label,note in zip(['urgent','non_urgent','unclear'],notes):
            decisions.append(dict(id=f'final_{group}_{label}',label=label,decision='accept',note=note))
    replacements={
        'final_targeted_0099_non_urgent':"Tomorrow's safety session is optional. Reply by 5 pm today only if you want to join; there is no requirement to attend.",
        'final_targeted_0099_unclear':"We are arranging a safety session and need to check who should attend. Please contact the organiser to find out whether you are required."}
    for row in decisions:
        if row['id'] in replacements:row.update(decision='revise',text=replacements[row['id']])
    path=ROOT/'data/synthetic/final_assistant_pilot_v1/assistant_review_decisions.json'
    with path.open('x',encoding='utf-8') as f:json.dump(decisions,f,ensure_ascii=False,indent=2)
    print('Recorded60 assistant decisions;58 unchanged and2 wording revisions. Human approvals:0.')


if __name__=='__main__':main()
