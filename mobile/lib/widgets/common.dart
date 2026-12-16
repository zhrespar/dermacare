import 'package:flutter/material.dart';

import 'package:go_router/go_router.dart';
import 'package:material_symbols_icons/symbols.dart';

import '../app/routes.dart';
import '../app/theme.dart';
import '../core/api_client.dart';
import '../core/config.dart';

/// Page layout with an optional bottom action button.
class PageScaffold extends StatelessWidget {
  const PageScaffold({
    super.key,
    required this.title,
    required this.children,
    this.action,
    this.actionLabel = 'Devam',
    this.actionKey = const Key('next'),
    this.busy = false,
    this.showDisabledAction = false,
  });

  final String title;
  final List<Widget> children;
  final VoidCallback? action;
  final String actionLabel;
  final Key actionKey;
  final bool busy;

  /// Keep the button visible (disabled) while [action] is null, e.g. until a form is valid.
  final bool showDisabledAction;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
          title: Text(title),
          leading: GoRouterState.of(context).matchedLocation == Routes.home
              ? null
              : IconButton(
                  key: const Key('back'),
                  tooltip: 'Geri',
                  icon: const Icon(Symbols.arrow_back_ios_new_rounded),
                  onPressed: () => context.canPop() ? context.pop() : context.go(Routes.home),
                ),
          actions: [
            IconButton(
              key: const Key('open-assistant'),
              tooltip: 'Asistana sor',
              icon: const Icon(Symbols.chat_bubble_rounded, color: Palette.pinkDeep),
              onPressed: () => context.push(Routes.assistant),
            ),
          ]),
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.fromLTRB(20, 12, 20, 24), children: children),
      ),
      bottomNavigationBar: action == null && !showDisabledAction
          ? null
          : SafeArea(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: FilledButton(
                  key: actionKey,
                  onPressed: busy ? null : action,
                  child: busy
                      ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2))
                      : Text(actionLabel),
                ),
              ),
            ),
    );
  }
}

class SectionTitle extends StatelessWidget {
  const SectionTitle(this.text, {super.key});
  final String text;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 20, bottom: 8),
        child: Text(text, style: Theme.of(context).textTheme.titleMedium),
      );
}

class InfoCard extends StatelessWidget {
  const InfoCard({super.key, required this.title, required this.body, this.tone = InfoTone.neutral});
  final String title;
  final String body;
  final InfoTone tone;

  @override
  Widget build(BuildContext context) {
    final (bg, fg, icon) = switch (tone) {
      InfoTone.good => (Palette.matcha, Palette.matchaDeep, Symbols.check_circle_rounded),
      InfoTone.warn => (Palette.butter, Palette.butterDeep, Symbols.lightbulb_rounded),
      InfoTone.stop => (const Color(0xFFFADADD), const Color(0xFFB4464F), Symbols.front_hand_rounded),
      InfoTone.neutral => (Palette.babyBlue, Palette.blueDeep, Symbols.info_rounded),
    };
    return Container(
      margin: const EdgeInsets.symmetric(vertical: 6),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(20)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Container(
          width: 36,
          height: 36,
          decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle),
          child: Icon(icon, size: 20, color: fg, fill: 1),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(title, style: Theme.of(context).textTheme.titleSmall),
            const SizedBox(height: 4),
            Text(body),
          ]),
        ),
      ]),
    );
  }
}

enum InfoTone { neutral, good, warn, stop }

class Disclaimer extends StatelessWidget {
  const Disclaimer({super.key});

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 24),
        child: Text(disclaimer, style: Theme.of(context).textTheme.bodySmall),
      );
}

String errorText(Object e) {
  if (e is ApiException) {
    return switch (e.code) {
      'invalid_credentials' => 'E-posta veya şifre hatalı.',
      'email_already_registered' => 'Bu e-posta zaten kayıtlı.',
      'image_too_large' => 'Fotoğraf çok büyük.',
      'model_backend_not_available' => 'Analiz servisi şu an kullanılamıyor.',
      _ => 'Sunucu hatası (${e.statusCode}).',
    };
  }
  return 'Sunucuya bağlanılamadı. İnternet bağlantınızı kontrol edin.';
}

void showError(BuildContext context, Object e) =>
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(errorText(e))));

/// Renders LLM text that may contain light Markdown: "**bold**" spans and "* " / "- " bullets.
/// Display only — the text itself (and its [S#] citations) is unchanged.
class LlmText extends StatelessWidget {
  const LlmText(this.text, {super.key});
  final String text;

  static final _bold = RegExp(r'\*\*(.+?)\*\*');

  List<InlineSpan> _inline(String line, TextStyle base) {
    final spans = <InlineSpan>[];
    var i = 0;
    for (final m in _bold.allMatches(line)) {
      if (m.start > i) spans.add(TextSpan(text: line.substring(i, m.start).replaceAll('*', '')));
      spans.add(TextSpan(text: m.group(1), style: base.copyWith(fontWeight: FontWeight.w700)));
      i = m.end;
    }
    if (i < line.length) spans.add(TextSpan(text: line.substring(i).replaceAll('*', '')));
    return spans;
  }

  @override
  Widget build(BuildContext context) {
    final base = DefaultTextStyle.of(context).style;
    final lines = text.replaceAll('\r', '').split('\n');
    final children = <Widget>[];
    var lastBlank = false;
    for (final raw in lines) {
      final t = raw.trimRight();
      if (t.trim().isEmpty) {
        if (!lastBlank && children.isNotEmpty) children.add(const SizedBox(height: 6));
        lastBlank = true;
        continue;
      }
      lastBlank = false;
      final bullet = RegExp(r'^\s*[\*\-•]\s+').firstMatch(t);
      final body = bullet == null ? t : t.substring(bullet.end);
      final rich = Text.rich(TextSpan(style: base, children: _inline(body, base)));
      children.add(bullet == null
          ? Padding(padding: const EdgeInsets.only(bottom: 2), child: rich)
          : Padding(
              padding: const EdgeInsets.only(bottom: 4),
              child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Padding(
                  padding: const EdgeInsets.only(top: 1, right: 8),
                  child: Text('•', style: base.copyWith(color: Palette.pinkDeep, fontWeight: FontWeight.w700)),
                ),
                Expanded(child: rich),
              ]),
            ));
    }
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: children);
  }
}
