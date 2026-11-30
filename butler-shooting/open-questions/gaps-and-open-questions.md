# What our analysis is missing, and what the public still argues about

*Written October 13, 2026; tightened October 15.*

Part 1 lists the weaknesses in our model of the Butler shooting, ranked by how much each could change the headline number: the chance that a shot aimed at Donald Trump hits only his ear. Part 2 lists the questions the public, Congress and independent analysts still argue about, ranked by how much readers will expect the article to address them.

The note draws on every file in the `butler-shooting` folder and on news coverage through October 2026. A longer, field-by-field inventory is in [full-reconstruction-inventory.md](full-reconstruction-inventory.md).

---

## Part 1. Weaknesses in our analysis

### 1. Nobody has measured which way Trump was facing when the first bullet arrived

Our 3D model can turn Trump's head to any angle and report the odds, and it has run about 250 angles. It cannot say which angle is the true one, and nothing in the model matters more. With his face turned toward the rifle, about 1 shot in 100 hits only the ear; turned 45 degrees away, none does.

The video can settle this. Several cameras filmed him at 6:11 p.m., including the C-SPAN broadcast and the news pool cameras, and two press photographers, Doug Mills of the New York Times and Evan Vucci of the Associated Press, took stills. Software that reads head angle from a face, such as the free research tool 3DDFA_V2, can measure his head in each frame. Knowing where each camera stood, we can convert those angles to the shooter's point of view. The result should be a range of likely angles, not one number.

One contradiction comes first. The New York Times reported that the bullet continued into the bleachers "to his left," yet the shooter was on Trump's right. The Times probably meant the camera's left, but we have not confirmed it. (The "Video sync and head pose" thread now owns this work.)

### 2. We are guessing how well Crooks's rifle was sighted in

A misaligned sight puts every shot a little high or to one side of the aim. The model guesses the size of that error from military studies of ordinary soldiers, which show it is often as large as the random scatter between shots, so the guess matters.

Two real shots can narrow it. The first bullet clipped the top of Trump's right ear; the second, according to the open-source researcher Oliver Alexander, hit the spectator David Dutch in the bleachers at almost the same height. Two shots at one height say something about how far up or down the sight was off. That fits Sam's rule that real shots check the model rather than found it.

### 3. We give the odds for one shot, not the whole attempt

The headline number is the chance that one shot hits only the ear. But Crooks fired three aimed shots in a second and a half before Trump dropped behind the podium. A reader asking "how lucky was he?" means: what were the odds that the first shot only grazed his ear and the next two missed as he fell? That number is lower. Computing it needs a model of how fast Trump fell, which the video can supply. It would sit beside the headline, not replace it.

### 4. The model treats every hit to the skull or neck as fatal

The model counts any bullet crossing the skull, brain or major neck vessels as "killed or seriously injured." In fact, a bullet striking the side of the skull at a shallow angle sometimes glances off or cuts a groove without entering the brain, and people survive. A shot a few millimeters inside the ear would be that kind of hit. Grading injuries (scalp only, glancing skull wound, brain wound, neck vessels or spine) and attaching survival rates from the medical literature would let us test claims like Trump's that the bullet came "an eighth of an inch" from killing him.

### 5. The model ignores what stood between Crooks and Trump

The model gives Crooks a clear view of Trump's whole upper body. In fact Trump stood behind a podium, with teleprompter stands nearby, and from Crooks's position to his right these may have hidden part of his chest and arm. This mainly affects the chest-aim scenario. It also raises a question for the article: was the head the shooter's only real target?

### 6. The model freezes Trump in place

The bullet took about 0.14 seconds to arrive, and Trump was turning his head and pointing at a chart. Moving at 10 to 20 centimeters a second, his head would have shifted 1.5 to 3 centimeters in that time, about the width of the strip of ear where a hit is survivable. The video measurements that give his head angle can give his head speed too.

### 7. We could ask the question backwards

The main question is: given how Crooks was likely to shoot, what were the odds of an ear-only hit? We could also ask: given that the first bullet touched Trump, how likely was it to touch only his ear? Or: given where it hit, where was Crooks most likely aiming? The first research thread found the actual first shot about 11 times more likely if Crooks aimed at the head than at the chest. A formal version of that calculation would make a good figure.

### 8. We assume a whole bullet hit Trump

The Federal Bureau of Investigation said in July 2024 that Trump was struck by "a bullet, whether whole or fragmented," and its director at the time, Christopher Wray, told Congress he was not sure it wasn't shrapnel. The model assumes a whole bullet flying straight, as the New York Times's three-dimensional reconstruction showed. A fragment would need its own small model. It is also a public question (Part 2, item 2).

### 9. Our map of the site is approximate

We know the distance from Crooks to Trump to within about 10 meters (roughly 135 meters) and the shot's downward angle to within about half a degree. Pennsylvania's public laser-scan maps (called LiDAR) and dated aerial photos would fix the firing position, the podium height and the roof's peak, and show whether the roof or the trees hid any part of Trump. This barely changes the headline number but makes the illustrations far more convincing.

### 10. We have not mapped where all eight bullets went

The headline does not depend on this, but the article will look incomplete without it. Crooks's later shots killed the volunteer fire chief Corey Comperatore and badly wounded David Dutch and James Copenhaver. In November 2025 the FBI said every round had been "accounted for" but published no map. Using the New York Times's and Oliver Alexander's work, we can draw our best estimate of each bullet's path and say how confident we are in each.

### 11. We need comparisons for perspective

The article needs comparisons: how often other rifle and pistol attacks on national leaders hit and killed their targets (John F. Kennedy in 1963, Ronald Reagan in 1981, Shinzo Abe in 2022, Robert Fico in 2024, and the second attempt on Trump in September 2024), plus everyday odds for the satirical side. Trump guessed his head turn's timing was "one tenth of one percent" luck; we can compare his guess with ours.

---

## Part 2. What people still argue about

### 1. Did turning his head save his life?

Trump has said that if he had not turned to look at the immigration chart, "that bullet would have hit me right in the head." This is the one big public question our model answers directly, and our early numbers suggest a twist. The turn pointed his face more toward the rifle, the only orientation in which a bullet can clip the ear without striking the skull. The turn may be what made an ear-only wound possible at all. The article should give this its own figure.

### 2. Was he really hit by a bullet, and why are his medical records unreleased?

In July 2024, the FBI director, Christopher Wray, told the House Judiciary Committee the bureau was not certain whether a bullet or shrapnel struck Trump. The FBI later said "a bullet, whether whole or fragmented." Trump's former White House physician, Representative Ronny Jackson, described a 2-centimeter wound across the top of the ear, down to the cartilage. No hospital records have been released, and the House task force that investigated the shooting says it never asked for them.

Sources: [WESA/AP on the FBI statement](https://www.wesa.fm/politics-government/2024-07-26/fbi-trump-indeed-struck-bullet-assassination-attempt); [Yahoo News on what is known about the wound](https://news.yahoo.com/news/dont-know-trumps-ear-wound-201057106.html).

### 3. Was it staged?

Some argue the shooting was staged, mostly because Trump's ear seemed to heal fast. The photo most often offered as proof shows an undamaged ear, but fact-checkers traced it to a video the golfer Bryson DeChambeau recorded in the first week of July, before the shooting. Surgeons quoted at the time said a shallow graze through cartilage can heal with little scar. Readers of a semi-satirical article will expect us to mention the theory, and our wound model can show what a graze that size should look like.

Sources: [Fact Crescendo fact-check](https://thailand.factcrescendo.com/english/?p=1624). An example of the claim, from a blog offering no evidence: [Corona Times News](https://coronatimesnews.substack.com/p/trump-ear-shows-no-hint-of-damage).

### 4. Did Crooks act alone?

The FBI says he did. In November 2025, its deputy director, Dan Bongino, said the bureau found "no motive" and "there is no cover-up here." On September 15, 2026, the FBI director, Kash Patel, told a Senate hearing that agents had looked for links between Crooks and anyone else and found none. The same day, Trump called the shooting a "Democrat plot" and said much of the FBI's file had been "missing, altered, corrupted, or gone" when he took office. ABC News noted he offered no evidence.

In September 2026, Senator Chuck Grassley released FBI records that left loose ends. According to news coverage (we have not read the records): a man resembling Crooks spent an hour at a gun shop with two unidentified men about two weeks before the shooting; Crooks met an unidentified man at his gun range the day before; the FBI found four encrypted email accounts linked to him in Germany, Belgium and New Zealand and asked those countries for help, with no answer recorded; an anonymous donor paid for his cremation; he received packages under the alias "Bob Dole"; and he owned 27 electronic devices. The House Oversight chairman, James Comer, said nothing in the files explained a motive. A poll a month after the shooting found more than half of Americans believed Crooks did not act alone.

Sources: [ABC News on Trump's claim](https://abcnews.com/Politics/trump-claims-butler-assassination-attempt-democrat-plot-showing/story?id=136468084); [Mediaite on the FBI's conclusion](https://www.mediaite.com/media/news/fbi-insists-no-cover-up-here-as-they-close-probe-on-trump-assassination-attempt); [PJ Media on the released records](https://pjmedia.com/kevindowneyjr/2026/09/15/a-new-butler-assassination-attempt-update-just-got-creepy-n4957281) (a partisan outlet); [WJLA on Comer's comments](https://wjla.com/news/nation-world/not-normal-oversight-chair-weighs-in-on-trumps-would-be-assassin-cremation-james-comer-epstein-files-fbi-christopher-wray-leon-black).

### 5. Why did he do it?

Nobody knows. As of September 2026, investigators had found no motive. Soon after the shooting, the FBI's Pittsburgh office called the rally a "target of opportunity" and said Crooks's online accounts showed a "mixture of ideologies." In 2025, reporters found he had at least 17 social media accounts.

### 6. How was that roof left unguarded?

In July 2026, the Department of Homeland Security's inspector general, the watchdog over the Secret Service, issued a final report on the shooting. We have read only news coverage of it. According to that coverage, local police sent more than 100 radio messages about a suspicious man before the shooting, and the Secret Service heard few of them. With no shared command room, the Secret Service got only a handful of calls and texts from local police, so it never learned that the man had a rangefinder and a rifle and had reached the roof. The Secret Service's drone-detection team failed to notice Crooks flying a small drone over the site earlier that day, partly because its operator was under-trained and its equipment malfunctioned. And when a Secret Service agent proposed parking large trucks to block the view from the roof to the stage, Trump's campaign staff refused because the trucks would be "too close to [President Trump's] press shot."

The Secret Service suspended six agents for 10 to 42 days without pay and fired no one. Senator David McCormick, a Republican who was at the rally, and Trump's son Eric say they are not satisfied with the answers. In March 2026, according to the partisan outlet RedState, the inspector general complained that the department was blocking his team's access to an intelligence program needed for the Butler review.

The trucks suit the satirical angle and tie directly to our geometry: the line of sight we model is the one they would have cut.

Sources: [Butler Eagle on the inspector general's report](https://www.butlereagle.com/20260705/key-findings-detailed-from-latest-report-on-trump-assassination-attempt-in-butler-county/); [PBS on the remaining questions](https://www.pbs.org/newshour/politics/questions-remain-at-secret-service-one-year-after-trump-rally-shooting); [RedState on the access dispute](https://redstate.com/rusty-weiss/2026/03/06/noem-saga-grows-more-bizarre-as-ig-accuses-dhs-of-blocking-investigations-including-one-involving-butler-n2199907).

### 7. Where did all eight bullets go, and was there a second gunman?

The FBI says every bullet is accounted for but has published no map. The House task force reported that the FBI could trace only six of the ten bullets fired that day: Crooks's eight, plus one each from a local police officer and the Secret Service sniper who killed Crooks. The audio analyst Catalin Grigoras claims the recordings show a second gun. Another acoustics expert, Robert Maher of Montana State University, contradicts him, as do the eight cartridge cases found beside Crooks and the FBI laboratory. Our bullet map (Part 1, item 10) would answer this directly.

### 8. Who stopped Crooks, and why did the Secret Service sniper take 16 seconds?

Representative Clay Higgins, a member of the House task force, says a local officer's shot hit Crooks's rifle stock and stopped him firing. The FBI says no forensic evidence proves it. A Secret Service counter-sniper killed Crooks about 16 seconds after his first shot. A new book by the journalist Ken Silva, *The Trump Assassination Plots*, examines both questions.

Source: [HotAir reprint of Harrison Berger's review in The American Conservative](https://hotair.com/headlines/2026/10/04/the-mysteries-of-butler-n3819596).

### 9. The other victims

David Dutch and James Copenhaver, the two spectators Crooks wounded, have sued the federal government, arguing the Secret Service's negligence caused their injuries. Wikipedia reports that Copenhaver died on September 23, 2026, and that Pennsylvania's attorney general attributed his death to complications of his wounds; his lawyer declined to give a cause. We have not confirmed this. Corey Comperatore's family still demands accountability, and his widow, Helen, has said she believes the government plotted the shooting.

On tone: the victims are the one subject where satire will land badly.

Sources: [Sinclair/CNY Central on the lawsuit](https://cnycentral.com/news/nation-world/two-men-shot-at-trump-rally-in-butler-pa-sue-the-united-states-thomas-matthew-crooks-pennsylvania-fbi-secret-service); [Wikipedia article on the shooting](https://en.wikipedia.org/wiki/Attempted_assassination_of_Donald_Trump_in_Pennsylvania).

---

## Which of these our model can answer

Our model answers questions 1 and 7 directly, and parts of 2 and 3. The rest (motive, accomplices, security failures and the victims) are reporting and context, not simulation.
