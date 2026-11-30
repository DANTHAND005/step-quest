import 'package:flutter/material.dart';

import '../api.dart';
import '../widgets.dart';
import 'crate_dialog.dart';
import 'quests_screen.dart';
import 'stats_screen.dart';

class TodayTab extends StatelessWidget {
  const TodayTab({super.key, required this.api});

  final Api api;

  @override
  Widget build(BuildContext context) {
    return LoadView<Map<String, dynamic>>(
      load: api.home,
      autoRefresh: const Duration(seconds: 5),
      builder: (context, me, reload) {
        final text = Theme.of(context).textTheme;
        final colors = Theme.of(context).colorScheme;
        final total = me['total'] as int;
        final progress = me['progress'] as Map<String, dynamic>;
        final goal = progress['goal'] as int;
        final today = me['today'] as int;
        final name = (me['profile'] as Map<String, dynamic>)['name'] as String;
        final coins = me['coins'] as int;
        final shop = (me['shop'] as List<dynamic>).cast<Map<String, dynamic>>();
        final gold = shop.firstWhere((p) => p['id'] == 'gold');
        final regular = shop.firstWhere((p) => p['id'] == 'lucky');

        return ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          children: [
            FadeSlideIn(
              child: Row(
                children: [
                  Avatar(name, item: me['avatar'] as String?, radius: 22),
                  const SizedBox(width: 12),
                  Text('Hi, $name', style: text.titleLarge),
                ],
              ),
            ),
            const SizedBox(height: 12),
            FadeSlideIn(
              index: 1,
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(24),
                  child: Column(
                    children: [
                      SizedBox.square(
                        dimension: 220,
                        child: Stack(
                          alignment: Alignment.center,
                          children: [
                            Positioned.fill(
                              child: TweenAnimationBuilder<double>(
                                tween: Tween(
                                    begin: 0,
                                    end: (today / goal).clamp(0.0, 1.0)),
                                duration: const Duration(milliseconds: 1000),
                                curve: Curves.easeOutCubic,
                                builder: (_, v, __) =>
                                    CircularProgressIndicator(
                                  value: v,
                                  strokeWidth: 18,
                                  strokeCap: StrokeCap.round,
                                  backgroundColor: colors.primaryContainer,
                                ),
                              ),
                            ),
                            Column(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                CountUp(
                                  me['today'] as int,
                                  style: text.displayMedium
                                      ?.copyWith(fontWeight: FontWeight.bold),
                                ),
                                Text('steps today', style: text.titleMedium),
                              ],
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 16),
                      Text(
                        today >= goal
                            ? 'Goal hit! \u{1F389}'
                            : '${formatNumber(goal - today)} steps to your goal',
                        style: text.bodyLarge,
                      ),
                      TextButton.icon(
                        onPressed: () => _pickGoal(context, api, goal, reload),
                        icon: const Icon(Icons.flag_outlined),
                        label: Text('Goal: ${formatNumber(goal)}'),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 8),
            FadeSlideIn(index: 2, child: _Progress(progress)),
            const SizedBox(height: 8),
            FadeSlideIn(
              index: 3,
              child: StatPair(
                  StatCard(
                    color: colors.secondaryContainer,
                    icon: Icons.calendar_today,
                    label: 'Last 7 days',
                    value: me['week'] as int,
                  ),
                  StatCard(
                    color: colors.tertiaryContainer,
                    icon: Icons.monetization_on_outlined,
                    label: 'Coins',
                    value: me['coins'] as int,
                  )),
            ),
            const SizedBox(height: 8),
            FadeSlideIn(
              index: 4,
              child: Card(
                child: ListTile(
                  contentPadding:
                      const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  leading:
                      const Text('\u{1F381}', style: TextStyle(fontSize: 36)),
                  title: Text(regular['name'] as String),
                  subtitle: const Text('Any rarity'),
                  trailing: FilledButton.icon(
                    onPressed: coins < (regular['price'] as int)
                        ? null
                        : () async {
                            await showCrateOpening(context, api,
                                product: 'lucky');
                            await reload();
                          },
                    icon: const Icon(Icons.monetization_on_outlined, size: 18),
                    label: Text('${regular['price']}'),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 8),
            FadeSlideIn(
              index: 5,
              child: Card(
                child: ListTile(
                  contentPadding:
                      const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  leading:
                      const Text('\u{1F3C6}', style: TextStyle(fontSize: 36)),
                  title: Text(gold['name'] as String),
                  subtitle: const Text('Rare or better'),
                  trailing: FilledButton.icon(
                    onPressed: coins < (gold['price'] as int)
                        ? null
                        : () async {
                            await showCrateOpening(context, api,
                                product: 'gold');
                            await reload();
                          },
                    icon: const Icon(Icons.monetization_on_outlined, size: 18),
                    label: Text('${gold['price']}'),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 8),
            FadeSlideIn(
              index: 6,
              child: Card(
                child: ListTile(
                  contentPadding:
                      const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  leading: const Icon(Icons.bar_chart_rounded, size: 32),
                  title: const Text('Your stats'),
                  subtitle: const Text('Charts, personal bests and friends'),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => Navigator.of(context).push(
                    MaterialPageRoute(builder: (_) => StatsScreen(api: api)),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 8),
            FadeSlideIn(
              index: 7,
              child: Card(
                child: ListTile(
                  contentPadding:
                      const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  leading: const Icon(Icons.emoji_events_outlined, size: 32),
                  title: const Text('Quests and shop'),
                  subtitle:
                      const Text('Earn coins daily, spend them on crates'),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () async {
                    await Navigator.of(context).push(
                      MaterialPageRoute(builder: (_) => QuestsScreen(api: api)),
                    );
                    await reload();
                  },
                ),
              ),
            ),
            if (total == 0) ...[
              const SizedBox(height: 24),
              Text(
                'No steps yet. Go to Profile to set up the iPhone Shortcut that syncs your steps.',
                style: text.bodyMedium,
                textAlign: TextAlign.center,
              ),
            ],
          ],
        );
      },
    );
  }
}

Future<void> _pickGoal(
  BuildContext context,
  Api api,
  int current,
  Future<void> Function() reload,
) async {
  var value = current.clamp(2000, 30000).toDouble();
  final save = await showModalBottomSheet<bool>(
    context: context,
    builder: (_) => StatefulBuilder(
      builder: (context, setState) => Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Daily step goal',
                style: Theme.of(context).textTheme.titleLarge),
            Text(
              formatNumber(value.round()),
              style: Theme.of(context)
                  .textTheme
                  .displaySmall
                  ?.copyWith(fontWeight: FontWeight.bold),
            ),
            Slider(
              value: value,
              min: 2000,
              max: 30000,
              divisions: 56,
              label: formatNumber(value.round()),
              onChanged: (v) => setState(() => value = v),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: const Text('Save goal'),
            ),
          ],
        ),
      ),
    ),
  );
  if (save != true || !context.mounted) return;
  await tryApi(context, () async {
    await api.setGoal(value.round());
    await reload();
  });
}

class _Progress extends StatelessWidget {
  const _Progress(this.p);

  final Map<String, dynamic> p;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final colors = Theme.of(context).colorScheme;
    final streak = p['streak'] as int;
    final level = p['level'] as int;
    final into = p['level_steps'] as int;
    final needs = p['level_needs'] as int;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Column(
              children: [
                SizedBox(
                  width: 64,
                  height: 64,
                  child: Align(
                    alignment: Alignment.bottomCenter,
                    child: AnimatedDefaultTextStyle(
                      duration: const Duration(milliseconds: 600),
                      style: TextStyle(
                          fontSize: (14 + level * 3).clamp(14, 56).toDouble(),
                          color: streak == 0 ? Colors.grey : null),
                      child: const Text('\u{1F525}'),
                    ),
                  ),
                ),
                Text('$streak ${streak == 1 ? 'day' : 'days'}',
                    style: text.titleSmall),
              ],
            ),
            const SizedBox(width: 20),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Level $level', style: text.titleMedium),
                  const SizedBox(height: 8),
                  AnimatedBar(
                      value: into / needs,
                      ms: 1000,
                      height: 12,
                      background: colors.primaryContainer),
                  const SizedBox(height: 4),
                  Text(
                      '${formatNumber(needs - into)} steps to level ${level + 1}',
                      style: text.bodySmall),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
