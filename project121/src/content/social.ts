/** Optional daily confidence challenges, rotating by difficulty. None require contact with strangers. */
export interface SocialChallenge {
  id: string;
  level: 1 | 2 | 3;
  context: 'self' | 'work' | 'daily-life' | 'phone';
  title: string;
  how: string;
}

export const SOCIAL_CHALLENGES: SocialChallenge[] = [
  { id: 'sc-intro-mirror', level: 1, context: 'self', title: 'Clear introduction (solo)', how: 'Say a 20-second introduction aloud: name, work, one thing you enjoy. Pause between sentences.' },
  { id: 'sc-question', level: 1, context: 'daily-life', title: 'Ask one genuine question', how: 'In a normal conversation today, ask one open question (“How did you get into…?”) and listen to the answer.' },
  { id: 'sc-paraphrase', level: 1, context: 'work', title: 'Listen and paraphrase', how: 'When someone explains something, repeat the key point back: “So the main thing is…”.' },
  { id: 'sc-explain-task', level: 2, context: 'work', title: 'Explain a task in three steps', how: 'Explain one work task to a colleague or to yourself aloud: first, then, finally.' },
  { id: 'sc-eye-contact', level: 1, context: 'daily-life', title: 'Comfortable eye contact', how: 'Where culturally appropriate, hold relaxed eye contact while greeting someone; look away naturally when thinking.' },
  { id: 'sc-disagree', level: 2, context: 'work', title: 'Polite disagreement', how: 'Prepare one sentence: “I see it a bit differently — here’s why…”. Use it if a real moment comes up, or practise aloud.' },
  { id: 'sc-60s', level: 2, context: 'self', title: '60-second explanation', how: 'Explain something you know well in 60 seconds with a beginning, middle and end. Time it.' },
  { id: 'sc-phone', level: 2, context: 'phone', title: 'Phone practice', how: 'Before a necessary call, write two opening lines. Speak slowly; it is fine to pause.' },
  { id: 'sc-thanks', level: 1, context: 'daily-life', title: 'Specific thanks', how: 'Thank someone for something specific: “Thanks for fixing that so quickly.”' },
  { id: 'sc-meeting-point', level: 3, context: 'work', title: 'Make one point in a meeting', how: 'Prepare one useful point or question beforehand and say it clearly in a meeting or call.' },
  { id: 'sc-arabic-greeting', level: 2, context: 'daily-life', title: 'Arabic greeting in real life', how: 'Greet a shopkeeper or colleague in Arabic and say thank you. A smile is enough if they reply quickly.' },
  { id: 'sc-story', level: 3, context: 'self', title: 'Tell a short story', how: 'Tell a 90-second story: situation, problem, action, result. Record privately if you want to compare later.' },
  { id: 'sc-feedback', level: 3, context: 'work', title: 'Ask for feedback', how: 'Ask one trusted person: “What is one thing I could explain more clearly?” Note it without judging yourself.' },
  { id: 'sc-recover', level: 2, context: 'self', title: 'Recover from a lost word', how: 'Practise aloud: when a word escapes you, pause and say “Let me put it another way…”, then continue.' },
];

export function challengeForDay(day: number): SocialChallenge {
  // Rotate gently: early weeks favour level 1, later weeks mix in harder ones.
  const week = Math.floor((day - 1) / 7) + 1;
  const maxLevel = week <= 3 ? 1 : week <= 8 ? 2 : 3;
  const pool = SOCIAL_CHALLENGES.filter((c) => c.level <= maxLevel);
  return pool[(day - 1) % pool.length];
}
