import javax.swing.*;
import java.awt.*;
import java.nio.charset.StandardCharsets;

public class StudyBuddy {
    private final JTextArea output = new JTextArea();
    private final JTextField input = new JTextField();
    private final JButton send = new JButton("Send");

    public StudyBuddy() {
        JFrame frame = new JFrame("StudyBuddy - Local AI");
        output.setEditable(false);
        output.setLineWrap(true);
        output.setWrapStyleWord(true);
        JPanel bar = new JPanel(new BorderLayout());
        bar.add(input, BorderLayout.CENTER);
        bar.add(send, BorderLayout.EAST);
        frame.add(new JScrollPane(output), BorderLayout.CENTER);
        frame.add(bar, BorderLayout.SOUTH);
        send.addActionListener(e -> ask());
        input.addActionListener(e -> ask());
        frame.setSize(650, 520);
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setLocationRelativeTo(null);
        frame.setVisible(true);
    }

    private void ask() {
        String question = input.getText().trim();
        if (question.isEmpty()) return;
        input.setText("");
        output.append("You: " + question + "\n");
        send.setEnabled(false);
        input.setEnabled(false);
        new Thread(() -> {
            String answer;
            try {
                String python = System.getProperty("os.name").startsWith("Windows") ? "py" : "python3";
                Process process = new ProcessBuilder(python, "-X", "utf8", "agent.py", question)
                        .redirectErrorStream(true).start();
                answer = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
                process.waitFor();
            } catch (Exception ex) {
                answer = "Could not start Python: " + ex.getMessage();
            }
            String result = answer;
            SwingUtilities.invokeLater(() -> {
                output.append("Buddy: " + result + "\n");
                send.setEnabled(true);
                input.setEnabled(true);
                input.requestFocusInWindow();
            });
        }).start();
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(StudyBuddy::new);
    }
}
