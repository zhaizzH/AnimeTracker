package top.zhaizz.agent.controller;

import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.UncheckedIOException;
import java.util.function.Consumer;

final class AgentSseResponseWriter {

    private AgentSseResponseWriter() {
    }

    static void forward(Consumer<Consumer<String>> upstream, HttpServletResponse response) throws IOException {

        final PrintWriter[] writerRef = new PrintWriter[1];
        upstream.accept(line -> {
            try {
                if (writerRef[0] == null) {
                    response.setContentType("text/event-stream");
                    response.setCharacterEncoding("UTF-8");
                    writerRef[0] = response.getWriter();
                }
                writerRef[0].write(line + "\n");
                writerRef[0].flush();
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        });
        if (writerRef[0] != null) {
            writerRef[0].close();
        }
    }
}
