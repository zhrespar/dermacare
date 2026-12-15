import 'package:flutter/material.dart';
import 'package:material_symbols_icons/symbols.dart';
import 'package:go_router/go_router.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import '../../app/theme.dart';
import '../../core/labels.dart' as l;
import '../../core/models.dart';
import '../../widgets/common.dart';

/// Every score component and every exclusion reason, so the result is auditable.
class ProductsScreen extends StatelessWidget {
  const ProductsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final r = AppScope.of(context).recommendation;
    final ranked = {for (final p in r?.ranked ?? <RankedProduct>[]) p.productId: p}.values.toList()
      ..sort((a, b) => b.totalScore.compareTo(a.totalScore));
    return PageScaffold(
      title: 'Ürün ayrıntıları',
      action: () {
        final app = AppScope.of(context);
        app.onboarding = false;
        app.tab = 0;
        app.update();
        context.go(Routes.home);
      },
      actionLabel: 'Ana sayfaya dön',
      children: [
        if (r == null) const Text('Henüz öneri yok.'),
        if (r != null) ...[
          Text('Kural sürümü ${r.rulesVersion} · Katalog ${r.catalogVersion ?? '—'}',
              style: Theme.of(context).textTheme.bodySmall),
          const SectionTitle('Önerilen ürünler'),
          if (ranked.isEmpty) const Text('Uygun ürün yok.'),
          for (final p in ranked) _ProductCard(p),
          if (r.excluded.isNotEmpty) ...[
            const SectionTitle('Elenen ürünler'),
            for (final e in r.excluded)
              ListTile(
                dense: true,
                leading: const Icon(Symbols.block_rounded),
                title: Text(e.productId),
                subtitle: Text(e.reasons.map(l.exclusionLabel).join(' · ')),
              ),
          ],
        ],
      ],
    );
  }
}

class _ProductCard extends StatelessWidget {
  const _ProductCard(this.p);
  final RankedProduct p;

  static const _parts = {
    'need_ingredient': ('İhtiyaç ve içerik uyumu', 50.0, Palette.pink, Symbols.labs_rounded),
    'profile_goal': ('Profil ve hedef uyumu', 25.0, Palette.babyBlue, Symbols.face_4_rounded),
    'routine_category': ('Rutin uyumu', 15.0, Palette.matcha, Symbols.routine_rounded),
    'preference': ('Tercihler', 10.0, Palette.butter, Symbols.favorite_rounded),
  };

  static String _tr(String r) {
    const terms = {
      'acne_care': 'akne bakımı',
      'wrinkle_care': 'kırışıklık bakımı',
      'under_eye_care': 'göz altı bakımı',
      'hydration': 'nemlendirme',
      'sun_protection': 'güneş koruması',
      'oily': 'yağlı',
      'dry': 'kuru',
      'combination': 'karma',
      'normal': 'normal',
    };
    for (final e in terms.entries) {
      r = r.replaceAll(e.key, e.value);
    }
    return r
        .replaceFirst(RegExp(r'^addresses: '), 'Hedef: ')
        .replaceFirst(RegExp(r'^key ingredients: '), 'Öne çıkan içerik: ')
        .replaceFirstMapped(RegExp(r'^suitable for (.+) skin$'), (m) => '${m[1]} cilde uygun')
        .replaceAll('matches stated goal', 'hedefinle uyumlu')
        .replaceAll('preferred category', 'tercih ettiğin tür');
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(p.brand.toUpperCase(), style: t.labelSmall?.copyWith(color: Palette.inkSoft, letterSpacing: 0.8)),
                const SizedBox(height: 2),
                Text(p.name, style: t.titleSmall),
              ]),
            ),
            const SizedBox(width: 10),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: BoxDecoration(color: Palette.pink, borderRadius: BorderRadius.circular(20)),
              child: Text('${p.totalScore.round()} puan',
                  style: t.labelMedium?.copyWith(color: Palette.pinkDeep, fontWeight: FontWeight.w700)),
            ),
          ]),
          const SizedBox(height: 12),
          for (final e in _parts.entries) ...[
            Row(children: [
              Icon(e.value.$4, size: 16, color: Palette.inkSoft),
              const SizedBox(width: 6),
              Expanded(child: Text(e.value.$1, style: t.bodySmall)),
              Text('${(p.breakdown[e.key] ?? 0).toStringAsFixed(1)} / ${e.value.$2.round()}', style: t.bodySmall),
            ]),
            const SizedBox(height: 4),
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: ((p.breakdown[e.key] ?? 0) / e.value.$2).clamp(0.0, 1.0),
                minHeight: 7,
                backgroundColor: e.value.$3.withValues(alpha: 0.45),
                color: Palette.pinkDeep,
              ),
            ),
            const SizedBox(height: 8),
          ],
          if (p.reasons.isNotEmpty)
            Wrap(spacing: 6, runSpacing: 6, children: [
              for (final r in p.reasons)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                  decoration: BoxDecoration(color: Palette.pinkSoft, borderRadius: BorderRadius.circular(14)),
                  child: Text(_tr(r), style: t.labelSmall),
                ),
            ]),
        ]),
      ),
    );
  }
}
