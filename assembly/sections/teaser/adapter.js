/* Glue that lets "Stuck in the Loop" (time-loop/00-teaser) run as the first section of the spine.
   build.py adds this file, and section.js, to a copy of the teaser; the teaser's own folder is never edited.
   The time-loop thread can paste these lines into its page, after which the copy needs no glue at all.
   It reaches the teaser's own globals (setSound, unlock, cur, target, enteredAt, enter, $) by name, because classic scripts on one page share them. */
(function () {
  if (!Spine.embedded) return;
  const css = document.createElement('style');
  // the spine asks about sound once for the whole piece, the hand-off to the opening replaces the Begin button, and the sources panel at the end carries the credits
  // the "Scroll" hint waits until the reader has answered the spine's sound prompt, which sits where the hint would be
  css.textContent = '.in-spine #gate, .in-spine #snd, .in-spine #go, .in-spine #endCredits { display: none !important; } .in-spine:not(.begun) #hint { visibility: hidden; }';
  document.head.appendChild(css);
  $('gate').hidden = true;
  setSound(Spine.sound);
  if (Spine.host.chosen) document.documentElement.classList.add('begun');

  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const radio = document.querySelector('#end .radio'), face = document.querySelector('#end .face');

  Spine.register({
    kind: 'scroll',
    sound(on) { setSound(on); },
    unlock() { unlock(); document.documentElement.classList.add('begun'); },
    enter() { cur = -1; },     // re-enter the current cut, so its video starts again
    leave() { document.querySelectorAll('video').forEach(v => v.pause()); },
    // the hand-off to the opening: the night behind the clock radio clears to show the broadcast underneath,
    // then the clock, stopped at 6:11 p.m., fades away over it
    handoff(k) {
      // the teaser holds each clip until it ends and queues the rest; once the hand-off starts, skip the queue to the 6:11 clock
      if (k > 0 && target >= 0 && cur !== target) { cur = target; enteredAt = performance.now(); enter(cur); }
      const bg = 1 - ss(0, 0.55, k), clock = 1 - ss(0.4, 0.9, k);
      document.documentElement.style.background = document.body.style.background = `rgba(11, 13, 16, ${bg})`;
      $('stage').style.background = `rgba(0, 0, 0, ${bg})`;
      radio.style.background = `rgba(11, 13, 16, ${bg})`;
      $('grain').style.opacity = 0.13 * bg; $('vig').style.opacity = bg;
      face.style.opacity = clock;
      $('endSub').style.opacity = 1 - ss(0.1, 0.4, k);   // the opening carries the same place and date in its corner
      face.style.transform = `scale(${(1 - 0.12 * ss(0.2, 0.9, k)).toFixed(4)})`;
    }
  });
})();
