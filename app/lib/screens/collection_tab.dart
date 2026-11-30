import 'package:flutter/material.dart';

import '../api.dart';
import '../widgets.dart';

class CollectionTab extends StatelessWidget {
  const CollectionTab({super.key, required this.api});

  final Api api;

  @override
  Widget build(BuildContext context) {
    return LoadView<Map<String, dynamic>>(
      load: api.collection,
      builder: (context, data, reload) {
        final text = Theme.of(context).textTheme;
        final items = data['items'] as List<dynamic>;
        final equipped = data['equipped'] as String?;
        final byRarity = <String, List<dynamic>>{};
        for (final i in items) {
          (byRarity[i['rarity']] ??= []).add(i);
        }
        final found = items.where((i) => i['owned'] == true).length;

        return ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          children: [
            FadeSlideIn(
              child: Text(
                  'Found $found of ${items.length}. Tap one to wear it.',
                  style: text.titleMedium),
            ),
            for (final (n, entry) in byRarity.entries.indexed) ...[
              const SizedBox(height: 20),
              FadeSlideIn(
                index: n,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      entry.key.toUpperCase(),
                      style: text.labelLarge?.copyWith(
                        color: rarityColors[entry.key],
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        for (final i in entry.value)
                          _Cell(
                            item: i['item'] as String,
                            count: i['count'] as int,
                            owned: i['owned'] == true,
                            color: rarityColors[entry.key]!,
                            worn: i['item'] == equipped,
                            onTap: () async {
                              await tryApi(context, () async {
                                await api.setAvatar(i['item'] as String);
                                await reload();
                              });
                            },
                          ),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ],
        );
      },
    );
  }
}

class _Cell extends StatelessWidget {
  const _Cell({
    required this.item,
    required this.count,
    required this.owned,
    required this.color,
    required this.worn,
    required this.onTap,
  });

  final String item;
  final int count;
  final bool owned;
  final Color color;
  final bool worn;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: owned ? onTap : null,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 300),
        curve: Curves.easeOutBack,
        width: 64,
        height: 64,
        transform: Matrix4.diagonal3Values(worn ? 1.12 : 1, worn ? 1.12 : 1, 1),
        transformAlignment: Alignment.center,
        decoration: BoxDecoration(
          color: color.withValues(alpha: owned ? 0.18 : 0.05),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
              color: color.withValues(alpha: owned ? 1 : 0.2),
              width: worn ? 4 : 1.5),
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            Owned('assets/characters/$item.png', owned: owned, size: 48),
            if (count > 1)
              Positioned(
                right: 4,
                bottom: 2,
                child: Text('x$count',
                    style: Theme.of(context).textTheme.labelSmall),
              ),
          ],
        ),
      ),
    );
  }
}
