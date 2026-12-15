import 'package:flutter/material.dart';
import 'package:material_symbols_icons/symbols.dart';
import 'package:go_router/go_router.dart';

import '../../app/routes.dart';
import '../../app/state.dart';
import '../../app/theme.dart';
import '../../core/labels.dart' as l;
import '../../core/models.dart';
import '../../widgets/common.dart';
import '../../widgets/mock_banner.dart';

/// Rule-engine routine (authoritative) + optional cited explanation (explains only, never changes it).
class RoutineScreen extends StatefulWidget {
  const RoutineScreen({super.key});

  @override
  State<RoutineScreen> createState() => _RoutineScreenState();
}

class _RoutineScreenState extends State<RoutineScreen> {
  Object? _error;
  bool _explaining = false;
  bool _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_started) return;
    _started = true;
    _load();
  }

  Future<void> _load() async {
    final app = AppScope.of(context);
    if (app.recommendation != null) return;
    setState(() => _error = null);
    try {
      app.recommendation = await app.api.recommend(analysisId: app.analysis?.id);
      app.update();
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _explain() async {
    final app = AppScope.of(context);
    setState(() => _explaining = true);
    try {
      app.explanation = await app.api.explain(app.recommendation!);
      app.update();
    } catch (e) {
      if (mounted) showError(context, e);
    } finally {
      if (mounted) setState(() => _explaining = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final r = app.recommendation;
    if (_error != null) {
      return PageScaffold(title: 'Rutinim', action: _load, actionLabel: 'Tekrar dene', children: [
        InfoCard(title: 'Rutin oluşturulamadı', body: errorText(_error!), tone: InfoTone.stop),
      ]);
    }
    if (r == null) {
      return const PageScaffold(title: 'Rutinim', children: [
        SizedBox(height: 80),
        Center(child: CircularProgressIndicator()),
      ]);
    }
    final byId = {for (final p in r.ranked) p.productId: p};
    final empty = r.morningRoutine.isEmpty && r.eveningRoutine.isEmpty;
    return PageScaffold(
      title: 'Rutinim',
      action: () => context.push(Routes.products),
      actionLabel: 'Ürün ayrıntıları',
      children: [
        if (app.analysis?.isMock ?? false) const MockBanner(),
        Wrap(spacing: 6, runSpacing: 6, children: [
          for (final n in r.needs)
            Chip(
              avatar: Icon(_needIcon[n] ?? Symbols.auto_awesome_rounded, size: 18, color: Palette.pinkDeep),
              label: Text(l.label(l.needs, n)),
              backgroundColor: Palette.pinkSoft,
            ),
        ]),
        if (empty)
          InfoCard(
            title: 'Henüz ürün önerilemiyor',
            body: r.catalogVersion == null
                ? 'Doğrulanmış ürün kataloğu henüz yüklenmedi.'
                : 'Katalogda profilinize ve kısıtlarınıza uyan ürün bulunamadı.',
            tone: InfoTone.warn,
          ),
        _routine(context, 'Sabah', r.morningRoutine, byId),
        _routine(context, 'Akşam', r.eveningRoutine, byId),
        if (r.missingInformation.isNotEmpty)
          InfoCard(
            title: 'Eksik bilgi',
            body: 'Daha isabetli öneriler için profilinizi tamamlayın: '
                '${r.missingInformation.map(_missing).join(', ')}.',
          ),
        const SectionTitle('Neden bu ürünler?'),
        if (app.explanation == null)
          OutlinedButton(
            key: const Key('explain'),
            onPressed: empty || _explaining ? null : _explain,
            child: Text(_explaining ? 'Hazırlanıyor…' : 'Açıklamayı göster'),
          )
        else
          _ExplanationView(app.explanation!),
        const Disclaimer(),
      ],
    );
  }

  String _missing(String m) => switch (m) {
        'allergies' => 'alerjiler',
        'sensitivity' => 'hassasiyet',
        'no_catalog_version' => 'ürün kataloğu',
        _ when m.startsWith('image_findings_withheld') => 'fotoğraf bulguları (güven düşük)',
        _ => m,
      };

  Widget _routine(BuildContext context, String title, List<RoutineStep> steps, Map<String, RankedProduct> byId) {
    if (steps.isEmpty) return const SizedBox.shrink();
    final morning = title == 'Sabah';
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Padding(
        padding: const EdgeInsets.only(top: 22, bottom: 10),
        child: Row(children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
            decoration: BoxDecoration(
              color: morning ? Palette.butter : Palette.babyBlue,
              borderRadius: BorderRadius.circular(30),
            ),
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              Icon(morning ? Symbols.clear_day_rounded : Symbols.bedtime_rounded,
                  size: 20, color: morning ? Palette.butterDeep : Palette.blueDeep, fill: 1),
              const SizedBox(width: 8),
              Text('$title rutini', style: Theme.of(context).textTheme.titleSmall),
            ]),
          ),
          const SizedBox(width: 10),
          Text('${steps.length} adım', style: Theme.of(context).textTheme.bodySmall),
        ]),
      ),
      for (final s in steps) _StepCard(step: s, product: byId[s.productId]),
    ]);
  }
}

const _needIcon = {
  'acne_care': Symbols.dermatology_rounded,
  'wrinkle_care': Symbols.airwave_rounded,
  'under_eye_care': Symbols.eye_tracking_rounded,
  'hydration': Symbols.humidity_high_rounded,
  'sun_protection': Symbols.clear_day_rounded,
};

const _catStyle = {
  'cleanser': (Symbols.soap_rounded, Palette.babyBlue),
  'treatment': (Symbols.lab_research_rounded, Palette.pink),
  'serum': (Symbols.water_drop_rounded, Palette.pink),
  'eye': (Symbols.eye_tracking_rounded, Palette.butter),
  'moisturizer': (Symbols.humidity_high_rounded, Palette.matcha),
  'sunscreen': (Symbols.clear_day_rounded, Palette.butter),
};

class _StepCard extends StatelessWidget {
  const _StepCard({required this.step, required this.product});
  final RoutineStep step;
  final RankedProduct? product;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final (icon, color) = _catStyle[step.category] ?? (Symbols.health_and_beauty_rounded, Palette.pink);
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Stack(clipBehavior: Clip.none, children: [
            Container(
              width: 50,
              height: 50,
              decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(16)),
              child: Icon(icon, color: Palette.ink, size: 26),
            ),
            Positioned(
              right: -6,
              top: -6,
              child: CircleAvatar(
                radius: 11,
                backgroundColor: Palette.pinkDeep,
                child: Text('${step.step}', style: const TextStyle(fontSize: 11, color: Colors.white)),
              ),
            ),
          ]),
          const SizedBox(width: 14),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Expanded(
                  child: Text(
                    (product?.brand ?? '').toUpperCase(),
                    style: t.labelSmall?.copyWith(color: Palette.inkSoft, letterSpacing: 0.8),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                  decoration: BoxDecoration(color: Palette.pinkSoft, borderRadius: BorderRadius.circular(20)),
                  child: Text('${product?.totalScore.round() ?? '-'} puan',
                      style: t.labelSmall?.copyWith(color: Palette.pinkDeep, fontWeight: FontWeight.w600)),
                ),
              ]),
              const SizedBox(height: 2),
              Text(product?.name ?? step.productId, style: t.titleSmall),
              const SizedBox(height: 4),
              Text(l.label(l.categories, step.category), style: t.labelMedium?.copyWith(color: Palette.pinkDeep)),
              if (step.usageInstructions != null) ...[
                const SizedBox(height: 4),
                Text(step.usageInstructions!, style: t.bodySmall, maxLines: 3, overflow: TextOverflow.ellipsis),
              ],
            ]),
          ),
        ]),
      ),
    );
  }
}

class _ExplanationView extends StatelessWidget {
  const _ExplanationView(this.e);
  final Explanation e;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(
            e.mode == 'llm_grounded' ? 'Kaynaklara dayalı açıklama' : 'Kural tabanlı açıklama',
            style: Theme.of(context).textTheme.labelLarge,
          ),
          const SizedBox(height: 8),
          LlmText(e.text, key: const Key('explanation-text')),
          if (e.citations.isNotEmpty) ...[
            const SizedBox(height: 12),
            Text('Kaynaklar', style: Theme.of(context).textTheme.labelLarge),
            for (final c in e.citations)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: SelectableText('[${c.sourceId}] ${c.title} — ${c.publisher}\n${c.sourceUrl}'),
              ),
          ] else
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(
                'Bu açıklama kuralların gerekçelerinden oluşturuldu; dış kaynak kullanılmadı.',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
        ]),
      ),
    );
  }
}
