# Quote verification

- Run: `data/v2_sonnet45/all_cases.json`
- Corpus: `data/corpus_final`
- Cases checked: **509**
- Quotes checked: **4775**
- Located verbatim in the source judgment: **4445 (93.1%)**
- Not located: **330**

## By field

| field | checked | verbatim | % |
|---|---:|---:|---:|
| `outcome.admissibility_rulings[]` | 774 | 729 | 94.2% |
| `nzbora_analysis.rights_breached[]` | 581 | 529 | 91.0% |
| `s30_3_factors.other_factors_relied_on[]` | 507 | 476 | 93.9% |
| `s30_2a_impropriety_finding` | 487 | 436 | 89.5% |
| `s30_3_factors.b_nature_of_impropriety` | 332 | 299 | 90.1% |
| `s30_3_factors.a_right_importance` | 315 | 296 | 94.0% |
| `s30_3_factors.d_seriousness_of_offence` | 303 | 279 | 92.1% |
| `s30_3_factors.c_nature_quality_of_evidence` | 297 | 287 | 96.6% |
| `s30_2b_balance.weight_given_to_impropriety` | 261 | 248 | 95.0% |
| `s30_3_factors.e_other_investigatory_techniques` | 224 | 209 | 93.3% |
| `s30_3_factors.h_urgency` | 191 | 183 | 95.8% |
| `s30_2b_balance.effective_credible_justice` | 180 | 162 | 90.0% |
| `s30_3_factors.f_alternative_remedies` | 178 | 174 | 97.8% |
| `s30_3_factors.g_avoid_physical_danger` | 145 | 138 | 95.2% |

## Quotes not located in the source

Each is reproduced in full so it can be checked by hand. A quote may fail
because it was fabricated, because it paraphrases, or because it stitches
together passages that are separated in the judgment. All three matter.

**R v Petricevich** — `s30_2b_balance.effective_credible_justice`
> There is nothing in the police action that requires the ultimate sanction of the evidence being ruled inadmissible... the actions of the police cannot be characterised as unfair to the appellant at common law. The conduct of the police is not such that the admission of the evidence could be said to bring the administration of justice into disrepute

**R v McGaughey** — `s30_3_factors.other_factors_relied_on[0]`
> The seriousness of the breach is diminished by the fact the warrant was not executed directly against the accused personally or at his home but rather was executed against historical records maintained by Telecom.

**R v Williams** — `s30_2a_impropriety_finding`
> The application for the warrant was drafted by Detective Reardon, and sworn by him... We agree with Heath J that the reference to motor vehicles in the plural in [14] of the affidavit does suggest a car ring and that this was pure speculation... we agree with Heath J that the application was minimalist and fatally deficient.

**R v Williams** — `outcome.admissibility_rulings[0]`
> Giving due weight to the quasi-constitutional character of the breach and its seriousness, the balancing test results in the exclusion of this evidence. We thus uphold Heath J's decision that the evidence obtained from the Patiki Road search should not be admitted under the Shaheed balancing test, although our reasoning differs from his.

**R v Yeh** — `s30_2a_impropriety_finding`
> She categorised the breach as neither minor nor technical... She found the locked door was analogous to a locked garden gate, and the presence of an intercom system was a clear sign that the occupants of the building, collectively and individually, had revoked any implied licence... She concluded there was no implied licence to enter... Entry to Shed 19 was unlawful... She readily concluded that t…

**R v Yeh** — `s30_3_factors.b_nature_of_impropriety`
> She considered that the overall unlawful entry into Shed 19 as more serious than the unlawful search of the car... she considered a more accurate characterisation was that the officers were over-zealous and allowed their perception of urgency to obscure what were obvious flaws in their course of action... We also concur in her finding that Sergeant O'Neill's belief that there was nothing wrong in …

**R v Yeh** — `s30_3_factors.h_urgency`
> She noted the Crown submission of perceived urgency, but considered a more accurate characterisation was that the officers were over-zealous and allowed their perception of urgency to obscure what were obvious flaws in their course of action... it is obvious that the situation could not have been as urgent as Sergeant O'Neill alleges in his evidence. If that was the case he would have tasked other…

**R v Yeh** — `s30_3_factors.other_factors_relied_on[1]`
> the sergeant accepted he had no reasonable grounds to believe in terms of the Misuse of Drugs Act... there was no evidence from the sergeant of efforts made by him to enquire whether or not a search warrant could be obtained as a matter of urgency. In any event he would have faced difficulties obtaining such a warrant based on his own evidence that, even with the information obtained from the sear…

**R v Foreman (No 2)** — `s30_3_factors.other_factors_relied_on[0]`
> The monitors' logs do not constitute full particulars of the private communications which the monitors were hearing, listening to, recording, and monitoring. It is no answer to assert that full particulars can be supplied of the relevant portions of the logs on which the Crown wishes to rely.

**R v Foreman (No 2)** — `outcome.admissibility_rulings[1]`
> The monitors' logs do not constitute full particulars of the private communications which the monitors were hearing, listening to, recording, and monitoring... The monitors' logs, on which the Crown wishes to rely to allow monitors to refresh their memory about conversations which they recorded in the logs, can[not] be received in evidence in Mr Foreman's High Court trial.

**Sullivan v Police** — `nzbora_analysis.rights_breached[0]`
> Keane J next confirmed that s 23 of the New Zealand Bill of Rights Act 1990 does not provide for access to a pen when detained.

**R v Spark** — `s30_2a_impropriety_finding`
> Mr Spark voluntarily provided computer password to police; this was far from an oppression or self-incrimination situation, let alone giving rise to miscarriage of justice

**R v Spark** — `outcome.admissibility_rulings[0]`
> Mr Spark voluntarily provided computer password to police; this was far from an oppression or self-incrimination situation, let alone giving rise to miscarriage of justice

**R v Collins** — `outcome.admissibility_rulings[0]`
> We are satisfied that there were reasonable grounds for suspicion that Mr Collins would have arms and/or drugs at West Coast Road

**Gallichan v Police** — `s30_2a_impropriety_finding`
> Both judges have, however, found that in fact they were [rights brought home to him]... there are now concurrent findings of fact in the courts below that the constable did convey to Mr Gallichan his rights, that Mr Gallichan understood them, and that he elected not to contact a lawyer.

**Gallichan v Police** — `outcome.admissibility_rulings[0]`
> Both judges have, however, found that in fact they were [rights brought home to him]... there are now concurrent findings of fact in the courts below that the constable did convey to Mr Gallichan his rights, that Mr Gallichan understood them, and that he elected not to contact a lawyer.

**Bloomfield v R** — `nzbora_analysis.rights_breached[0]`
> The Constable cautioned Ms Bloomfield, explain to her her rights under the Bill of Rights Act

**G (CA206/10) v R** — `s30_2a_impropriety_finding`
> The Judge held that when preparing the pre-sentence report the probation officer was not under any general duty to caution G under s 23. Nor, the Judge held, could the officer have anticipated the retrial or that G might be at risk of incriminating himself. In no sense, the Judge held, could the officer be said to have acted recklessly or in bad faith.

**Dixon v R** — `nzbora_analysis.rights_breached[0]`
> the removal of the newspaper from the air vent after the constable found that no-one was at home was at least a trespass and arguably amounted to a search

**Dixon v R** — `s30_2a_impropriety_finding`
> the removal of the newspaper from the air vent after the constable found that no-one was at home was at least a trespass and arguably amounted to a search... the police had no statutory authority to conduct the search of Mr Dixon's vehicle... the admissions constitute evidence which has been unfairly obtained

**Dixon v R** — `s30_3_factors.other_factors_relied_on[2]`
> there is a clear breach of Rule 9 of the Judges Rules... The purpose of the Rule is to establish an accurate record of what is said by a suspect... The Rule also exists, as a matter of fairness to the suspect, to allow an opportunity to correct or add to the record of what has been said... We regard this case as involving a serious breach of Rule 9 with significant unfairness to Mr Ashby.

**Shirinov v R** — `s30_3_factors.d_seriousness_of_offence`
> Even putting to one side the applicant's previous offending, the present charges must be characterised as serious. Over a gram of methamphetamine was found in the vehicle, plus some cutting agent and electronic scales. The tick lists provide evidence of transactions in excess of $64,000.

**Hodgkinson v R** — `nzbora_analysis.rights_breached[0]`
> Judge Wilson held that the entry on 7 April 2008 was unlawful and Mr Downs for the Crown did not dispute that finding before us.

**Hodgkinson v R** — `s30_3_factors.e_other_investigatory_techniques`
> The affidavit supporting the application for W2 specifically addressed the question of other investigatory techniques. The deponent, Detective Dunhill, identified eight other investigatory techniques and explained why the police regarded them as impracticable in the circumstances. Judge Wilson accepted that, while other investigatory techniques were available, they were not practicable given the r…

**Balfour v R** — `s30_3_factors.a_right_importance`
> the search was a serious infringement on the right to be free from unreasonable search and seizure; there was a significant infringement of the privacy rights of the applicants, particularly in so far as the search related to their home

**Hunt v R** — `s30_3_factors.a_right_importance`
> We consider that the rights primarily breached by the police were of property (ie to be free of trespass). None of the appellants enjoyed this right in relation to the Paekoa Track area (as trespassers themselves) and such rights were not held at all by many of the appellants in relation to the Rangitihi or Whetu Road areas. To the extent that there was any breach of reasonable expectations of pri…

**Corless v R** — `nzbora_analysis.rights_breached[0]`
> Accordingly, we conclude that when he went over the fence, Sergeant Salton acted unlawfully, in breach of the implied licence. While, as this Court observed in Williams that a 'minor or technical' breach may not make an unlawful search, the breach of the implied licence was more than 'merely minor or technical'. Accordingly, we conclude that Sergeant Salton's conduct was unreasonable, in terms of …

**Corless v R** — `s30_2a_impropriety_finding`
> Having found that Sergeant Salton was in breach of an implied licence, the Judge held that evidence obtained from the subsequent search was 'improperly obtained', for the purposes of s 30(2)(a) of the Evidence Act.

**Hamed v R** — `s30_2a_impropriety_finding`
> the disputed evidence improperly obtained by trespass where warrants invalid and breach of s 21 NZBORA by covert filming

**Hamed v R** — `s30_3_factors.other_factors_relied_on[1]`
> rule of law considerations are also engaged... Admission of evidence so obtained compounds the breach of s 21 and art 17 and, through evasion of the requirement of lawful authority, is inconsistent with the rule of law

**G (CA741/11) v R** — `s30_3_factors.a_right_importance`
> One must accord a private computer significant weight. As we have said, it has the potential to contain private material of a personal nature both in terms of correspondence (for example, emails) and personal records (for example, accounts, banking information and the like)... the privacy interest under consideration is only the computer... In Durham, above n 3 at [71], this Court described the pr…

**G (CA741/11) v R** — `s30_3_factors.b_nature_of_impropriety`
> We do not accept that the evidence supports any suggestion of bad faith... This was an error but it was not a case of bad faith or even recklessness. Section 108 is not a provision the officer would deal with on a daily basis and this is simply an example of a mistake being made. No further more pejorative label is merited... The circumstances surrounding the seizure itself do not aggravate the si…

**Lorigan v R** — `s30_2a_impropriety_finding`
> the actions of the police were lawful... we conclude that the actions of the police were lawful. That is so even if enhanced-vision equipment is used... the surveillance was reasonable

**Lorigan v R** — `s30_3_factors.a_right_importance`
> if there had been any breach of the Bill of Rights, it would have been regarded as trivial or at least not very serious... The majority of the Supreme Court considered that there was no reasonable expectation of privacy on a public road, and Elias CJ considered that the expectation of privacy in that environment was at a low level.

**Lorigan v R** — `outcome.admissibility_rulings[0]`
> the evidence obtained admissible under s 30 EA and would remain so even had breach occurred given seriousness of offending and public interest in its use

**Hall v R** — `s30_2a_impropriety_finding`
> The Police were therefore lawfully on the premises and the evidence of the cannabis growing operation, which was discovered following the search of the premises, was therefore lawfully obtained.

**Hall v R** — `outcome.admissibility_rulings[0]`
> The Police were therefore lawfully on the premises and the evidence of the cannabis growing operation, which was discovered following the search of the premises, was therefore lawfully obtained.

**Tye v R** — `s30_3_factors.c_nature_quality_of_evidence`
> There is no doubt that the quality of the video footage of 10 May 2009 is high. It is real evidence which links the appellant to the activities that took place within the shed... We consider that Judge Tompkins was correct to conclude that the evidence has 'strong probative value'.

**Edmonds v R** — `s30_3_factors.e_other_investigatory_techniques`
> Given the circumstances facing the police that day, the fairer course would have been to have had the appellant return for interview the following day or later the same day after the full stories of the three other offenders were available to an interviewing officer. These statements could then have been given collectively (with exceptions for different detail) to the appellant and the interview t…

**Healy v R** — `nzbora_analysis.rights_breached[0]`
> to the extent that the New Zealand Bill of Rights Act 1990 (NZBORA) protects privacy interests, such interests are unlikely to exist in relation to activities visible from a public place and, in any event, the images were captured by a private citizen, not the police or any other state agency, so it is doubtful that NZBORA applies

**Healy v R** — `s30_2a_impropriety_finding`
> Whether or not the Privacy Commissioner's Guidelines were complied with when the security camera was mounted by Micron Securities on the exterior of its premises cannot, in our view, determine the admissibility of any footage of events in public view in the present case. First, the Guidelines do not create legally enforceable rights. Second, to the extent that the New Zealand Bill of Rights Act 19…

**Beckham v R** — `s30_3_factors.f_alternative_remedies`
> not every violation of legal professional privilege should result in a stay. This is particularly so when other options — such as exclusion of evidence obtained in breach of privilege — are available.

**Beckham v R** — `outcome.admissibility_rulings[0]`
> We are satisfied that in each of the three applications for interception warrants in October, November and December 2008 the police properly met the requirements of s 14(2)(e)(ii)... Here the requirements of s 14(2)(e)(ii) of the MDAA were met on the facts and the information provided was available to ensure that the Judge could be satisfied of at least one of the requirements of s 15(1)(c)(i)—(ii…

**Matthews v Police** — `s30_2a_impropriety_finding`
> In conclusion I find that Mr Matthews' witness statement was not obtained 'unfairly' in terms of s 30(5)(c) of the Act.

**Matthews v Police** — `outcome.admissibility_rulings[0]`
> In conclusion I find that Mr Matthews' witness statement was not obtained 'unfairly' in terms of s 30(5)(c) of the Act.

**Comins v R** — `s30_2a_impropriety_finding`
> Any evidence obtained as a result of the search was therefore improperly obtained in terms of s 30(5)(a) of the Evidence Act 2006.

**Comins v R** — `outcome.admissibility_rulings[0]`
> We consider the search of the backpack was both unlawful and unreasonable... Any evidence obtained as a result of the search was therefore improperly obtained in terms of s 30(5)(a) of the Evidence Act 2006.

**Hoete v R** — `s30_2b_balance.effective_credible_justice`
> In reaching this conclusion in this case we are satisfied that, taking into account the need for an effective and credible system of justice in the context of this case and in the longer term, the evidence should be admitted notwithstanding its provenance. The criterion 'cuts both ways'. New Zealand has departed from the prima facie exclusion rule, and, while the rule of law must be protected by e…

**Kondratyeva v R** — `s30_3_factors.b_nature_of_impropriety`
> It cannot be said in terms of s 30(3)(b) that it was deliberate, reckless or done in bad faith. The inspectors would have thought that they had permission. The Judge's characterisation of the breach as he saw it as 'not significant' was correct.

**R v Falala** — `s30_3_factors.a_right_importance`
> The sanctity of the home, and the right to privacy in a dwelling, while not set out in the New Zealand Bill of Rights Act 1990, is a fundamental right of importance to New Zealanders. The intrusion on those rights here was serious, by the forced opening of a door and entry into the home of Mr Falala in the early hours of the morning. While it was not accompanied by violence or intimidatory conduct…

**R v Falala** — `s30_3_factors.d_seriousness_of_offence`
> The fact that the prosecution of nine serious burglaries and assaults and a taking of intimate film would fail without the evidence, in the context of this particular case, is a factor that in my assessment works neither for nor against admission. While the consequence of exclusion for the Crown is severe, so is the consequence of admission from Mr Falala's perspective. I do not feel able to concl…

**R v Falala** — `nzbora_analysis.rights_breached[0]`
> Mr Falala's repetition of wish not to make a statement made the Police persistence unacceptable and in breach of the s 23(4) New Zealand Bill of Rights Act 1990 right

**R v Eddy** — `s30_3_factors.a_right_importance`
> There was breach of the three rights prescribed by the Bill of Rights Act. Perhaps the most fundamental right is the right to counsel because, as was stated by the Supreme Court of Canada, this is an important means by which other rights are properly upheld... The fundamental nature of the right to counsel, and other rights engaged when police want to interview a person, and particularly one who h…

**R v Eddy** — `s30_2b_balance.effective_credible_justice`
> These and related points of principle were stated in the judgments in Hamed v R... An effective and credible system of justice and the impropriety may both require exclusion... Applying these principles to the range of matters discussed, I am satisfied that exclusion of the evidence which I have found was improperly obtained is proportionate to the range of improprieties.

**R v Eddy** — `outcome.admissibility_rulings[0]`
> I am satisfied that the evidence from the first interview was improperly obtained because of the combined effect of a number of matters... the interview should not have gone ahead when it did because of the discussions between Detective Cleary and Ms Dyhrberg; the police officers persisted in their questioning when Mr Eddy said he wanted his lawyer to be present; steps were not immediately taken t…

**Ioane v R** — `s30_2b_balance.effective_credible_justice`
> We agree with the submission by Mr Marshall that exclusion in the present circumstances would be disproportionate to any impropriety.

**Ioane v R** — `outcome.admissibility_rulings[0]`
> We are satisfied that the evidence obtained in the search and subsequent interview was admissible.

**Wichman v R** — `s30_3_factors.a_right_importance`
> the element of undermining rights... the police, knowing that the suspect has exercised his right to silence, use an undercover interview to interrogate or otherwise actively elicit information that would not normally have been disclosed in conversation. Intervention is justified on the policy ground that such behaviour may undermine suspects' rights.

**Wichman v R** — `s30_3_factors.b_nature_of_impropriety`
> the police evidently believed they were entitled to behave in this way... In inviting W to confess and assuring him his confession would have no adverse consequences Police had practiced deceit on a substantial scale

**Kumar v R** — `s30_3_factors.d_seriousness_of_offence`
> it is common ground that murder is the most serious of all criminal offences. And, as Venning J noted, it is in the public interest that people who kill others are apprehended and convicted. However, these two statutory considerations do not justify admission of evidence where the circumstances in which it was obtained show a high degree of police impropriety. The end does not justify the means.

…and 270 more.