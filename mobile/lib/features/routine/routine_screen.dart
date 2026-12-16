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
      if (steps.any((s) => s.priority != null)) _PriorityStrip(steps: steps, byId: byId),
      for (var i = 0; i < steps.length; i++)
        _TimelineStep(
          step: steps[i],
          product: byId[steps[i].productId],
          first: i == 0,
          last: i == steps.length - 1,
          morning: morning,
        ),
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

String _ing(String inci) =>
    inci.toLowerCase().split(' ').map((w) => w.isEmpty ? w : '${w[0].toUpperCase()}${w.substring(1)}').join(' ');

/// One short, product-specific sentence: what it targets for this user + the active ingredients + fit.
String whyText(RoutineStep step, RankedProduct? p) {
  final parts = <String>[];
  if (step.focus.isNotEmpty) parts.add('${step.focus.map((n) => l.label(l.needs, n)).join(' ve ')} için');
  if (step.keyIngredients.isNotEmpty) parts.add('${step.keyIngredients.take(2).map(_ing).join(', ')} içerir');
  final skin = p?.reasons.firstWhere((r) => r.startsWith('suitable for '), orElse: () => '');
  if (skin != null && skin.isNotEmpty) {
    final code = skin.replaceAll('suitable for ', '').replaceAll(' skin', '');
    parts.add('${l.label(l.skinTypes, code).toLowerCase()} cilde uygun');
  }
  if (parts.isEmpty) parts.add('${l.label(l.categories, step.category)} adımı için en uygun doğrulanmış ürün');
  return '${parts.join('; ')}.';
}

class _PriorityStrip extends StatelessWidget {
  const _PriorityStrip({required this.steps, required this.byId});
  final List<RoutineStep> steps;
  final Map<String, RankedProduct> byId;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final top = steps.where((s) => s.priority != null).toList()..sort((a, b) => a.priority!.compareTo(b.priority!));
    return Card(
      color: Palette.butter.withValues(alpha: 0.55),
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            const Icon(Symbols.star_rounded, size: 20, color: Palette.butterDeep, fill: 1),
            const SizedBox(width: 6),
            Text('Senin için en önemli 3 ürün', style: t.titleSmall),
          ]),
          const SizedBox(height: 8),
          for (final s in top)
            Padding(
              padding: const EdgeInsets.only(top: 4),
              child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                CircleAvatar(
                  radius: 10,
                  backgroundColor: Palette.butterDeep,
                  child: Text('${s.priority}', style: const TextStyle(fontSize: 11, color: Colors.white)),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text.rich(TextSpan(children: [
                    TextSpan(
                        text: '${byId[s.productId]?.brand ?? ''} ${byId[s.productId]?.name ?? s.productId}',
                        style: const TextStyle(fontWeight: FontWeight.w600)),
                    TextSpan(
                        text: s.focus.isEmpty
                            ? ''
                            : ' — ${s.focus.map((n) => l.label(l.needs, n).toLowerCase()).join(', ')}'),
                  ])),
                ),
              ]),
            ),
        ]),
      ),
    );
  }
}

const _action = {
  'cleanser': 'Yüzünü yıka ve temizle',
  'treatment': 'Bakım ürününü uygula',
  'serum': 'Serumu uygula',
  'eye': 'Göz çevresine sür',
  'moisturizer': 'Nemlendir',
  'sunscreen': 'Güneşten koru',
};

/// One step of the routine drawn as a timeline: glowing numbered node + gradient rail + product card.
class _TimelineStep extends StatelessWidget {
  const _TimelineStep({
    required this.step,
    required this.product,
    required this.first,
    required this.last,
    required this.morning,
  });
  final RoutineStep step;
  final RankedProduct? product;
  final bool first, last, morning;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final (icon, color) = _catStyle[step.category] ?? (Symbols.health_and_beauty_rounded, Palette.pink);
    final glow = step.priority != null ? Palette.pinkDeep : (morning ? Palette.butterDeep : Palette.blueDeep);
    final rail = LinearGradient(
      begin: Alignment.topCenter,
      end: Alignment.bottomCenter,
      colors: morning ? const [Palette.butter, Palette.pink] : const [Palette.babyBlue, Palette.pink],
    );
    return IntrinsicHeight(
      child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        SizedBox(
          width: 46,
          child: Stack(alignment: Alignment.topCenter, children: [
            Positioned(
              top: first ? 18 : 0,
              bottom: last ? null : 0,
              height: last ? 18 : null,
              child: Container(
                  width: 4, decoration: BoxDecoration(gradient: rail, borderRadius: BorderRadius.circular(4))),
            ),
            Container(
              margin: const EdgeInsets.only(top: 4),
              width: 34,
              height: 34,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: Colors.white,
                border: Border.all(color: glow, width: 2.5),
                boxShadow: [
                  BoxShadow(color: glow.withValues(alpha: 0.55), blurRadius: 14, spreadRadius: 1),
                  BoxShadow(color: color.withValues(alpha: 0.9), blurRadius: 4),
                ],
              ),
              child: Text('${step.step}', style: TextStyle(fontWeight: FontWeight.w800, color: glow, fontSize: 15)),
            ),
          ]),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Padding(
              padding: const EdgeInsets.only(top: 9, bottom: 6),
              child: Row(children: [
                Icon(icon, size: 18, color: glow),
                const SizedBox(width: 6),
                Text(_action[step.category] ?? l.label(l.categories, step.category),
                    style: t.titleSmall?.copyWith(color: Palette.ink)),
              ]),
            ),
            _StepCard(step: step, product: product),
            const SizedBox(height: 6),
          ]),
        ),
      ]),
    );
  }
}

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
              width: 58,
              height: 58,
              clipBehavior: Clip.antiAlias,
              decoration: BoxDecoration(
                color: step.imageUrl == null ? color : Colors.white,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: color, width: 1.5),
              ),
              child: step.imageUrl == null
                  ? Icon(icon, color: Palette.ink, size: 26)
                  : Image.network(
                      step.imageUrl!,
                      fit: BoxFit.contain,
                      errorBuilder: (_, __, ___) => Icon(icon, color: Palette.ink, size: 26),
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
              Row(children: [
                Text(l.label(l.categories, step.category), style: t.labelMedium?.copyWith(color: Palette.pinkDeep)),
                if (step.priority != null) ...[
                  const SizedBox(width: 8),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                    decoration: BoxDecoration(color: Palette.butter, borderRadius: BorderRadius.circular(20)),
                    child: Text('Öncelik ${step.priority}',
                        style: t.labelSmall?.copyWith(color: Palette.butterDeep, fontWeight: FontWeight.w700)),
                  ),
                ],
              ]),
              const SizedBox(height: 6),
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(color: Palette.pinkSoft, borderRadius: BorderRadius.circular(10)),
                child: Text('Neden: ${whyText(step, product)}', style: t.bodySmall?.copyWith(color: Palette.ink)),
              ),
              if (step.usageInstructions != null) ...[
                const SizedBox(height: 6),
                Text(step.usageInstructions!, style: t.bodySmall, maxLines: 2, overflow: TextOverflow.ellipsis),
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
