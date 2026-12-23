// Welcome sequence for new sign-ups to Money Mondays (form key finance-fridays).
// Shape copied from Ramit Sethi's 7-email welcome (18-23 Apr 2026), letter style like Denise
// Duffield-Thomas and Mind Money Balance (bold text links, no buttons). Content is Joel's own:
// the £150k story from his dictated voice memo, the gym story from his memo, Josh's quote from his
// testimonial video. See wow-intelligence-hub/.../harvest/_analysis/BIG_SENDERS_SEQUENCES.md.
//
// afterHours = hours after sign-up. Email 1 goes instantly from the sign-up form.

// 23 Dec 2026: rewritten for high earners with irregular income, approved by Joel
// (research/2026-12-23-welcome-emails-high-earners). The one ask is the free Cash Flow Session, emails 5 to 7.

module.exports = {
  footerReason: 'you signed up for Money Mondays at wayofwealthcoaching.com',
  emails: [
    {
      id: '01-welcome',
      afterHours: 0,
      subject: "you're in (and one quick question)",
      preheader: "What lands in your inbox, and when.",
      body: `
Hey {{name}},

Welcome to Money Mondays. I'm really glad you're here.

Quick hello first. I'm Joel. I've got an MSc in Behavioural Economics and I'm a Qualified Financial Planner. But honestly, I didn't get into this because I was good with money. I got into it because I wasn't. More on that later this week.

Now, here's what lands in your inbox:

- **Every Monday:** Money Mondays. The big money changes happening around the world, what they mean for you, and what you can actually do about them.
- **Every Thursday:** a short letter from me on why your brain does what it does with money, and what actually helps.

A lot of what I write is for people who earn well, but never the same amount twice. Maybe you act, play poker, work on contracts or live on commission. One month is huge, the next one goes quiet. If that's you, this first week is about that.

Two small asks.

**Hit reply and tell me one thing.** What's the money thing bugging you most right now? One line is plenty. Your replies come straight to me.

**Move this email to your Primary tab**, or star it, so the next ones don't get lost in Promotions.

Tomorrow I'll give you one number to find. It's the first one I'd look at.

Joel
MSc Behavioural Economics | Qualified Financial Planner
`,
    },
    {
      id: '02-quick-win',
      afterHours: 20,
      subject: "how bad was your worst month?",
      preheader: "Two numbers to put side by side today.",
      body: `
Hey {{name}},

Like I said yesterday, I've got a number for you to find.

When your money goes up and down, which month do you plan around? A lot of us plan like every month is going to be a good month. Then a quiet one turns up and it feels like an emergency.

So let's start with the worst one.

1. **Open your banking app and look back over the last 12 months.** Find the month when the least came in. Write it down.
2. **Now write down what your life costs in a month.** Rent or mortgage, food, bills, everything you need to live.
3. **Put the two numbers side by side.**

Let's say your life costs £5,000 a month, and your worst month brought in £2,000. That's a £3,000 gap. So one of your big months has to pay for that, before you spend any of it.

And please check the app, don't guess. What you think you spend and what you spend are completely different numbers. I've seen this with every single client I've worked with. And it's normal.

If your worst month covers your life, brilliant, you've got room. If it doesn't, now you know what your big months are for.

Hit reply and tell me: **what surprised you?** You don't need to send me the numbers.

Tomorrow, I'll show you why earning more doesn't fix this on its own.

Joel
`,
    },
    {
      id: '03-more-money',
      afterHours: 44,
      subject: "why the £20,000 month still disappears",
      preheader: "And why a quiet month hurts so much after it.",
      body: `
Hey {{name}},

This one might sting a little.

You earn £10,000 a month, and your expenses are £10,000 a month. You earn £20,000, and all of a sudden your lifestyle is £20,000 a month too.

So that's why you can earn a fortune and still feel suffocated.

In behavioural economics, this is called hedonic adaptation. Basically, you don't get used to more money. You get used to the new normal, and then you need more.

Now, why does this matter so much when your income goes up and down?

Well, because your lifestyle goes up with the big month, and then the money comes back down. The flat, the car and the restaurants don't. Once you're used to living on £10,000, going back to £5,000 is very difficult.

So decide where the big one goes before it arrives. A fixed share for later, and a fixed share for now. And if some of it is for tax, that part isn't yours. I'll say it again. It is not yours.

You still get to enjoy it. You've just made the decision while you're calm, and not on the day it lands.

Does that make sense?

Hit reply and tell me: **when a big payment lands, what's the first thing you do with it?** No judgement. I'm just curious.

Joel

P.S. Tomorrow, the story of how I learned all this the hard way. It involves £150,000 and two messages on my phone.
`,
    },
    {
      id: '04-my-story',
      afterHours: 68,
      subject: "£150,000 gone. Then the second message.",
      preheader: "The morning I found out.",
      body: `
Hey {{name}},

I remember it like it was yesterday, honestly.

I was teaching myself to trade. No degree. I was buying on leverage and adding more almost every week. Add more. Add more.

Then around February 2021, my account started to blow up. It was growing by ten grand every other day. It went from three grand, to ten k, all the way to one fifty k by around May. I was like, oh my god, I'm going to the moon. I thought I was a genius.

Then it crashed. I told myself it's fine, it's fine, it's just a little bump. It went down to a hundred k. Maybe eighty. Three months of panic.

And then, as fast as I'd made the one fifty k, I lost it even faster.

I remember waking up the next morning and meditating for twenty minutes to calm my mind down. Then I looked at my phone. Two messages.

The first one said: your account has been liquidated.

The second was from the girl I was seeing, saying she couldn't do this anymore.

I didn't just get punched in the face once. I got punched in the face twice. I was numb. I literally couldn't speak.

That day I said to myself, I will do whatever it takes to make sure this never happens again. So I went and got my master's in behavioural economics, and then I became a financial planner. I wanted to understand what had actually happened to me.

And what I learned is that when things are going good, we just think it's going to go on forever. That's when you start being cautious.

So if you've had a huge run and then watched it go, I get it. I've done it with £150,000.

More of my story soon.

Joel

P.S. I'm so grateful for that morning now, because it changed my life. But wow, did I drop the ball on life-changing money.
`,
    },
    {
      id: '05-meet-josh',
      afterHours: 92,
      subject: "who's in charge, you or your money?",
      preheader: "Josh said it better than I can.",
      body: `
Hey {{name}},

I want you to meet Josh.

Josh is a head chef on a yacht, and he worked with me one to one. Here's how he put it, in his own words:

*"You've removed money from the pedestal for me. You've put me back on the pedestal. Now it's just a tool. I am in control of it. It is not in control of me."*

I love that line, because that's like the whole thing, right?

Now think about your last few months. A big payment lands and you feel amazing. Then it goes quiet, and you start checking your account, or you stop looking at it at all. It's the same you. The money is just deciding how you feel that week.

Taking it off the pedestal doesn't mean caring less about money. You just get to be the one in charge of it.

[Watch Josh say it himself here](https://wayofwealthcoaching.com/testimonials/josh-pedestal.mp4).

And if you want to look at your own numbers with me, that's what my Cash Flow Session is for. It's 75 minutes, live on screen. We put your real numbers in, and you leave knowing how much you actually need to earn. It's free.

**[Book your free Cash Flow Session here](https://wayofwealthcoaching.com/your-number/)**

Joel
`,
    },
    {
      id: '06-recap-offer',
      afterHours: 140,
      subject: "what if every month paid you the same?",
      preheader: "Even when your income doesn't.",
      body: `
Hey {{name}},

Quick look back at this week. You've:

- found your worst month, if you did the exercise
- seen why a £20,000 month can still disappear
- heard how I lost £150,000, and what it taught me
- met Josh, who took money off the pedestal

Now, you could stop here. You read the emails, you nod, you think "yeah, that's me", and then nothing changes. Knowing isn't the same as doing. I know that one personally.

So here's what it looks like to do it with me. It's called the Money Story Method. Twelve weeks, one to one, just you and me.

- **First, we get your real numbers.** What comes in, what goes out, and what a normal month costs you.
- **Then we build your system.** Every payment that lands gets split: tax, a buffer for the quiet months, and a wage for you. The aim is that you pay yourself the same every month, whether it was a huge one or a slow one.
- **Then we look at why it hasn't stuck before.** Where your money story comes from, and what you do when a big month hits.
- **Then we map out what's next.** We put your numbers on screen and look at two futures side by side.

Lynton, a personal trainer I worked with, put it like this: *"I have a plan, I have a system, and that's been working."*

It starts with a free Cash Flow Session. 75 minutes, live on screen, with your real numbers. If we're a fit, I'll tell you about the twelve weeks at the end. If not, you still leave with your report.

**[Book your free Cash Flow Session here](https://wayofwealthcoaching.com/your-number/)**

Joel
`,
    },
    {
      id: '07-not-ready',
      afterHours: 188,
      subject: "\"I'll sort it after the next big one\"",
      preheader: "Saving starts next month. Every single month.",
      body: `
Hey {{name}},

Have you ever said this to yourself?

"I just need to have one more good month, and then I'll be okay."

I get it. I thought more money would solve my problems too, because money meant security and safety.

But then the good month comes, and it gets spent. So we wait for the next one. And saving starts next month, every single month.

I learned something about this in the gym, of all places. On the days I didn't want to go, the best thing to do was just open the front door. As soon as I took that first step outside, my whole attitude changed. It taught me that the hardest step is leaving the door.

So you don't need to wait for the next big one. A quiet month is a good time to start, because you can see what your life really costs.

If you want to take that first step with me, book a free Cash Flow Session. It's 75 minutes, live on screen, and rough numbers are fine.

**[Book your free Cash Flow Session here](https://wayofwealthcoaching.com/your-number/)**

And if now's not the time, that's completely fine. From here you'll get Money Mondays every Monday, and a short letter from me every Thursday. I'm really glad you're here.

Joel

P.S. Reply any time. Your replies come straight to me.
`,
    },
  ],
};
