import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/models.dart';
import '../providers/providers.dart';
import '../widgets/fade_slide_in.dart';
import '../widgets/match_card.dart';

const _exampleQuestions = [
  'Where is the login function?',
  'How does authentication work?',
  'Which file contains API calls?',
  'Where is the database connection implemented?',
];

class UploadChatScreen extends ConsumerStatefulWidget {
  const UploadChatScreen({super.key});

  @override
  ConsumerState<UploadChatScreen> createState() => _UploadChatScreenState();
}

class _UploadChatScreenState extends ConsumerState<UploadChatScreen> {
  final _questionController = TextEditingController();
  bool _uploading = false;
  bool _asking = false;
  String? _uploadError;

  @override
  void dispose() {
    _questionController.dispose();
    super.dispose();
  }

  Future<void> _pickAndUploadZip() async {
    final result = await FilePicker.pickFiles(type: FileType.custom, allowedExtensions: ['zip'], withData: true);
    if (result == null || result.files.isEmpty) return;
    if (result.files.single.bytes == null) {
      setState(() => _uploadError = 'File selected but no data was returned. Try again.');
      return;
    }

    setState(() {
      _uploading = true;
      _uploadError = null;
    });

    try {
      final api = ref.read(apiClientProvider);
      final json = await api.uploadRepository(result.files.single.bytes!, result.files.single.name);
      ref.read(currentRepoProvider.notifier).state = RepoInfo.fromJson(json);
      ref.read(chatHistoryProvider.notifier).clear();
      ref.invalidate(dashboardProvider);
      ref.invalidate(repoHistoryProvider);
    } catch (e) {
      setState(() => _uploadError = e.toString());
    } finally {
      if (mounted) setState(() => _uploading = false);
    }
  }

  Future<void> _askQuestion([String? presetQuestion]) async {
    final repo = ref.read(currentRepoProvider);
    final question = (presetQuestion ?? _questionController.text).trim();
    if (repo == null || question.isEmpty || _asking) return;

    setState(() => _asking = true);
    _questionController.clear();

    try {
      final api = ref.read(apiClientProvider);
      final json = await api.chatQuery(repo.repoId, question);
      final matches = (json['matches'] as List).map((m) => ChatMatch.fromJson(m)).toList();
      ref.read(chatHistoryProvider.notifier).add(ChatEntry(question: question, matches: matches));
      ref.invalidate(dashboardProvider);
    } catch (e) {
      ref.read(chatHistoryProvider.notifier).add(ChatEntry(question: question, error: e.toString()));
    } finally {
      if (mounted) setState(() => _asking = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final repo = ref.watch(currentRepoProvider);
    final history = ref.watch(chatHistoryProvider);
    final scheme = Theme.of(context).colorScheme;

    return Scaffold(
      appBar: AppBar(title: const Text('Chat With Your Codebase')),
      body: repo == null ? _buildUploadPrompt(scheme) : _buildChatUi(repo, history, scheme),
    );
  }

  Widget _buildUploadPrompt(ColorScheme scheme) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 88,
              height: 88,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [scheme.primary.withValues(alpha: 0.18), scheme.tertiary.withValues(alpha: 0.10)],
                ),
                shape: BoxShape.circle,
              ),
              child: Icon(Icons.folder_zip_rounded, size: 40, color: scheme.primary),
            ),
            const SizedBox(height: 22),
            Text('Upload a repository to get started',
                style: Theme.of(context).textTheme.titleMedium, textAlign: TextAlign.center),
            const SizedBox(height: 8),
            Text(
              'Upload a .zip of a codebase and ask questions like "where is the login function?"',
              textAlign: TextAlign.center,
              style: TextStyle(color: scheme.onSurfaceVariant, height: 1.4),
            ),
            const SizedBox(height: 26),
            if (_uploadError != null) ...[
              Text(_uploadError!, style: TextStyle(color: scheme.error), textAlign: TextAlign.center),
              const SizedBox(height: 12),
            ],
            FilledButton.icon(
              onPressed: _uploading ? null : _pickAndUploadZip,
              icon: _uploading
                  ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
                  : const Icon(Icons.upload_file_rounded, size: 19),
              label: Text(_uploading ? 'Processing...' : 'Choose .zip file'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildEmptyChatState(RepoInfo repo, ColorScheme scheme) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.forum_outlined, size: 36, color: scheme.onSurfaceVariant.withValues(alpha: 0.5)),
            const SizedBox(height: 10),
            Text('Ask a question about ${repo.repoName}', style: TextStyle(color: scheme.onSurfaceVariant)),
            const SizedBox(height: 18),
            Text('Try one of these', style: TextStyle(fontSize: 12, color: scheme.onSurfaceVariant.withValues(alpha: 0.8))),
            const SizedBox(height: 10),
            Wrap(
              alignment: WrapAlignment.center,
              spacing: 8,
              runSpacing: 8,
              children: _exampleQuestions
                  .map((q) => ActionChip(
                        label: Text(q, style: const TextStyle(fontSize: 12.5)),
                        avatar: Icon(Icons.bolt_rounded, size: 15, color: scheme.primary),
                        onPressed: _asking ? null : () => _askQuestion(q),
                      ))
                  .toList(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildChatUi(RepoInfo repo, List<ChatEntry> history, ColorScheme scheme) {
    return Column(
      children: [
        Container(
          width: double.infinity,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          decoration: BoxDecoration(
            color: scheme.primary.withValues(alpha: 0.08),
            border: Border(bottom: BorderSide(color: scheme.outlineVariant.withValues(alpha: 0.5))),
          ),
          child: Row(
            children: [
              Icon(Icons.check_circle_rounded, size: 17, color: scheme.primary),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  '${repo.repoName} — ${repo.fileCount} files, ${repo.chunkCount} chunks indexed',
                  style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600),
                  overflow: TextOverflow.ellipsis,
                ),
              ),
              TextButton(
                onPressed: () {
                  ref.read(currentRepoProvider.notifier).state = null;
                  ref.read(chatHistoryProvider.notifier).clear();
                },
                child: const Text('Change'),
              ),
            ],
          ),
        ),
        Expanded(
          child: history.isEmpty
              ? _buildEmptyChatState(repo, scheme)
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: history.length + (_asking ? 1 : 0),
                  itemBuilder: (context, i) {
                    if (i == history.length) {
                      return const _SearchingIndicator();
                    }
                    final entry = history[i];
                    return Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Align(
                          alignment: Alignment.centerRight,
                          child: Container(
                            margin: const EdgeInsets.only(bottom: 12),
                            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                            decoration: BoxDecoration(color: scheme.primary, borderRadius: BorderRadius.circular(16)),
                            child: Text(entry.question, style: TextStyle(color: scheme.onPrimary)),
                          ),
                        ),
                        if (entry.error != null)
                          Text(entry.error!, style: TextStyle(color: scheme.error))
                        else
                          ...entry.matches!.asMap().entries.map(
                                (e) => FadeSlideIn(index: e.key, child: MatchCard(match: e.value)),
                              ),
                        const SizedBox(height: 8),
                      ],
                    );
                  },
                ),
        ),
        SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _questionController,
                    decoration: const InputDecoration(hintText: 'Ask about this codebase...'),
                    onSubmitted: (_) => _askQuestion(),
                  ),
                ),
                const SizedBox(width: 8),
                IconButton.filled(
                  onPressed: _asking ? null : _askQuestion,
                  icon: _asking
                      ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                      : const Icon(Icons.send),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

/// A small "thinking" bubble shown while a chat query is in flight -- makes
/// the wait feel like the app is doing something (searching embeddings)
/// rather than just frozen.
class _SearchingIndicator extends StatefulWidget {
  const _SearchingIndicator();

  @override
  State<_SearchingIndicator> createState() => _SearchingIndicatorState();
}

class _SearchingIndicatorState extends State<_SearchingIndicator> with SingleTickerProviderStateMixin {
  late final AnimationController _controller =
      AnimationController(vsync: this, duration: const Duration(milliseconds: 1100))..repeat();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
            decoration: BoxDecoration(
              color: scheme.surfaceContainerLow,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: List.generate(3, (i) {
                return AnimatedBuilder(
                  animation: _controller,
                  builder: (context, _) {
                    final t = (_controller.value - i * 0.2) % 1.0;
                    final scale = 0.6 + 0.4 * (1 - (t - 0.5).abs() * 2).clamp(0.0, 1.0);
                    return Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 2),
                      child: Transform.scale(
                        scale: scale,
                        child: Container(
                          width: 7,
                          height: 7,
                          decoration: BoxDecoration(color: scheme.primary, shape: BoxShape.circle),
                        ),
                      ),
                    );
                  },
                );
              }),
            ),
          ),
        ],
      ),
    );
  }
}
