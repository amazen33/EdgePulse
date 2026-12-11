package com.edgepulse.platform.identity.logging;

import java.io.StringWriter;
import org.apache.logging.log4j.Level;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.core.Logger;
import org.apache.logging.log4j.core.appender.WriterAppender;
import org.apache.logging.log4j.core.layout.PatternLayout;

/** Capture formatted warnings, including any attached exception, from one service logger. */
public final class WarningCapture implements AutoCloseable {
    private final StringWriter output = new StringWriter();
    private final Logger logger;
    private final WriterAppender appender;
    private final Level previousLevel;

    public WarningCapture(Class<?> source) {
        logger = (Logger) LogManager.getLogger(source);
        appender = WriterAppender.newBuilder().setName("request-log-test")
                .setTarget(output).setLayout(PatternLayout.newBuilder().withPattern("%msg%n%throwable").build())
                .build();
        appender.start();
        logger.addAppender(appender);
        previousLevel = logger.getLevel();
        logger.setLevel(Level.WARN);
    }

    public String text() {
        return output.toString();
    }

    @Override
    public void close() {
        logger.removeAppender(appender);
        logger.setLevel(previousLevel);
        appender.stop();
    }
}
