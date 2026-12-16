import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:material_symbols_icons/symbols.dart';

import '../../app/state.dart';
import '../../core/models.dart';
import '../../app/routes.dart';
import '../../app/theme.dart';
import '../../widgets/common.dart';

/// Cosmetic Q&A. Answers come only from verified catalog sources (RAG) and carry citations.
class AssistantScreen extends StatefulWidget {
  const AssistantScreen({super.key});

  @override
  State<AssistantScreen> createState() => _AssistantScreenState();
}

class _Turn {
  _Turn(this.question);
  final String question;
  AssistantAnswer? answer;
  Object? error;
}

class _AssistantScreenState extends State<AssistantScreen> {
  final _ctrl = TextEditingController();
  final _turns = <_Turn>[];
  bool _busy = false;

  static const _examples = [
    'Yağlı ve akneye eğilimli cilt için hangi temizleyiciler var?',
    'Göz çevresi için hangi ürünler var?',
    'Niasinamid içeren serumlar hangileri?',
  ];

  Future<void> _send([String? text]) async {
    final q = (text ?? _ctrl.text).trim();
    if (q.length < 2 || _busy) return;
    final turn = _Turn(q);
    setState(() {
      _turns.add(turn);
      _busy = true;
      _ctrl.clear();
    });
    try {
      final prev = [
        for (final t in _turns)
          if (t != turn && t.answer != null) t.question
      ];
      turn.answer = await AppScope.of(context).api.ask(q, history: prev);
    } catch (e) {
      turn.error = e;
    }
    if (mounted) setState(() => _busy = false);
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Cilt bakım asistanı')),
      body: SafeArea(
        child: Column(children: [
          Expanded(
            child: ListView(padding: const EdgeInsets.fromLTRB(20, 12, 20, 12), children: [
              const InfoCard(
                title: 'Kaynaklı cevaplar',
                body: 'Cevaplar yalnızca doğrulanmış ürün kaynaklarına dayanır ve kaynak gösterilir.',
              ),
              if (_turns.isEmpty) ...[
                const SectionTitle('Örnek sorular'),
                for (final e in _examples)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: ActionChip(
                      avatar: const Icon(Symbols.forum_rounded, size: 18, color: Palette.pinkDeep),
                      backgroundColor: Palette.surface,
                      label: Text(e),
                      onPressed: () => _send(e),
                    ),
                  ),
              ],
              for (final t in _turns) ...[
                Align(
                  alignment: Alignment.centerRight,
                  child: Container(
                    margin: const EdgeInsets.only(top: 12, left: 40),
                    padding: const EdgeInsets.all(12),
                    decoration: const BoxDecoration(
                      color: Palette.pink,
                      borderRadius: BorderRadius.only(
                        topLeft: Radius.circular(20),
                        topRight: Radius.circular(20),
                        bottomLeft: Radius.circular(20),
                        bottomRight: Radius.circular(6),
                      ),
                    ),
                    child: Text(t.question),
                  ),
                ),
                _AnswerBubble(turn: t),
              ],
              if (_busy) const Padding(padding: EdgeInsets.all(16), child: Center(child: CircularProgressIndicator())),
            ]),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
            child: Row(children: [
              Expanded(
                child: TextField(
                  key: const Key('assistant-input'),
                  controller: _ctrl,
                  maxLength: 500,
                  decoration: const InputDecoration(hintText: 'Bir soru yazın…', counterText: ''),
                  onSubmitted: (_) => _send(),
                ),
              ),
              const SizedBox(width: 8),
              IconButton.filled(
                  style: IconButton.styleFrom(backgroundColor: Palette.pinkDeep, fixedSize: const Size(52, 52)),
                  key: const Key('assistant-send'),
                  onPressed: _busy ? null : _send,
                  icon: const Icon(Symbols.send_rounded)),
            ]),
          ),
        ]),
      ),
    );
  }
}

const _actions = {
  'complete_profile': ('Cilt profilini doldur', Symbols.face_retouching_natural_rounded, Routes.profile),
  'start_analysis': ('Yüz analizi yap', Symbols.photo_camera_rounded, Routes.capture),
  'build_routine': ('Rutinimi oluştur', Symbols.clear_day_rounded, Routes.routine),
};

class _AnswerBubble extends StatelessWidget {
  const _AnswerBubble({required this.turn});
  final _Turn turn;

  @override
  Widget build(BuildContext context) {
    final c = Theme.of(context).colorScheme;
    final a = turn.answer;
    if (turn.error != null) return Padding(padding: const EdgeInsets.only(top: 8), child: Text(errorText(turn.error!)));
    if (a == null) return const SizedBox.shrink();
    final badge = switch (a.mode) {
      'llm_grounded' => 'Yapay zekâ cevabı (${a.provider}) · kaynaklı',
      'safety_refusal' => 'Güvenlik: tıbbi soru',
      _ => 'Doğrulanmış kaynaklar (LLM kullanılmadı)',
    };
    return Container(
      margin: const EdgeInsets.only(top: 8, right: 24),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: a.mode == 'safety_refusal' ? Palette.butter : Palette.surface,
        borderRadius: const BorderRadius.only(
          topLeft: Radius.circular(20),
          topRight: Radius.circular(20),
          bottomRight: Radius.circular(20),
          bottomLeft: Radius.circular(6),
        ),
        border: Border.all(color: c.outline),
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Icon(
            a.mode == 'safety_refusal' ? Symbols.front_hand_rounded : Symbols.verified_rounded,
            size: 16,
            color: a.mode == 'safety_refusal' ? Palette.butterDeep : Palette.matchaDeep,
            fill: 1,
          ),
          const SizedBox(width: 6),
          Expanded(child: Text(badge, key: const Key('assistant-mode'), style: Theme.of(context).textTheme.labelSmall)),
        ]),
        const SizedBox(height: 6),
        LlmText(a.answer, key: const Key('assistant-answer')),
        if (a.actions.isNotEmpty) ...[
          const SizedBox(height: 10),
          Wrap(spacing: 8, runSpacing: 8, children: [
            for (final act in a.actions)
              if (_actions[act] case (final label, final icon, final route))
                FilledButton.tonalIcon(
                  key: Key('assistant-action-$act'),
                  onPressed: () => context.push(route),
                  icon: Icon(icon, size: 18),
                  label: Text(label),
                ),
          ]),
        ],
        if (a.citations.isNotEmpty)
          Theme(
            data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
            child: ExpansionTile(
              tilePadding: EdgeInsets.zero,
              dense: true,
              title: Text('Kaynaklar (${a.citations.length})', style: Theme.of(context).textTheme.labelLarge),
              children: [
                for (final s in a.citations)
                  Align(
                    alignment: Alignment.centerLeft,
                    child: Text('[${s.sourceId}] ${s.title} — ${s.publisher}',
                        style: Theme.of(context).textTheme.bodySmall),
                  ),
              ],
            ),
          ),
      ]),
    );
  }
}
