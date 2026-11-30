import 'package:flutter/material.dart';

import '../api.dart';
import '../widgets.dart';
import 'crate_dialog.dart';

class QuestsScreen extends StatelessWidget {
  const QuestsScreen({super.key, required this.api});

  final Api api;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Quests and shop')),
      body: LoadView<(List<dynamic>, List<dynamic>, int)>(
        load: () async {
          final all =
              await Future.wait<Object>([api.quests(), api.shop(), api.me()]);
          return (
            all[0] as List<dynamic>,
            all[1] as List<dynamic>,
            (all[2] as Map<String, dynamic>)['coins'] as int
          );
        },
        builder: (context, data, reload) {
          final (quests, shop, coins) = data;
          final text = Theme.of(context).textTheme;
          final colors = Theme.of(context).colorScheme;

          Future<void> run(Future<void> Function() action) async {
            await tryApi(context, action);
            await reload();
          }

          return ListView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.all(16),
            children: [
              FadeSlideIn(
                child: StatCard(
                  color: colors.tertiaryContainer,
                  icon: Icons.monetization_on_outlined,
                  label: 'Your coins',
                  value: coins,
                ),
              ),
              const SizedBox(height: 20),
              Text('Daily quests', style: text.titleLarge),
              Text('Fresh ones every morning.', style: text.bodyMedium),
              const SizedBox(height: 8),
              for (final (n, q) in quests.indexed)
                FadeSlideIn(
                  index: n + 1,
                  child: _QuestTile(
                    quest: q as Map<String, dynamic>,
                    onClaim: () => run(() => api.claimQuest(q['id'] as String)),
                  ),
                ),
              const SizedBox(height: 20),
              Text('Shop', style: text.titleLarge),
              Text('Spend coins on crates.', style: text.bodyMedium),
              const SizedBox(height: 8),
              for (final (n, p) in shop.indexed)
                FadeSlideIn(
                  index: n + quests.length + 1,
                  child: Card(
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(
                          horizontal: 16, vertical: 8),
                      leading: Text(
                          p['id'] == 'gold' ? '\u{1F3C6}' : '\u{1F381}',
                          style: const TextStyle(fontSize: 36)),
                      title: Text(p['name'] as String),
                      subtitle: Text(
                          p['id'] == 'gold' ? 'Rare or better' : 'Any rarity'),
                      trailing: FilledButton.icon(
                        onPressed: coins < (p['price'] as int)
                            ? null
                            : () async {
                                await showCrateOpening(context, api,
                                    product: p['id'] as String);
                                await reload();
                              },
                        icon: const Icon(Icons.monetization_on_outlined,
                            size: 18),
                        label: Text('${p['price']}'),
                      ),
                    ),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }
}

class _QuestTile extends StatelessWidget {
  const _QuestTile({required this.quest, required this.onClaim});

  final Map<String, dynamic> quest;
  final VoidCallback onClaim;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final colors = Theme.of(context).colorScheme;
    final target = quest['target'] as int;
    final steps = (quest['steps'] as int).clamp(0, target);
    final done = quest['done'] as bool;
    final claimed = quest['claimed'] as bool;
    return Card(
      color: done && !claimed ? colors.primaryContainer : null,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(quest['name'] as String, style: text.titleMedium),
                  const SizedBox(height: 8),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: LinearProgressIndicator(
                      value: steps / target,
                      minHeight: 10,
                      backgroundColor: colors.primaryContainer,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text('${formatNumber(steps)} / ${formatNumber(target)} steps',
                      style: text.bodySmall),
                ],
              ),
            ),
            const SizedBox(width: 16),
            if (claimed)
              const Icon(Icons.check_circle, size: 32)
            else
              FilledButton(
                onPressed: done ? onClaim : null,
                child: Text('+${quest['reward']}'),
              ),
          ],
        ),
      ),
    );
  }
}
