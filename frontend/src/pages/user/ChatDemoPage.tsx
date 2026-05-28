import { useState } from "react";
import type { AxiosError } from "axios";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Button,
  Card,
  Input,
  List,
  Space,
  Statistic,
  Typography,
  message,
} from "antd";

import { createChatCompletion, getWallet } from "../../api/billing";
import type { ChatCompletionResponse, ChatMessage } from "../../types/billing";

const userId = "u_123";

function createRequestId() {
  return `chat_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
}

function getErrorMessage(error: unknown) {
  const axiosError = error as AxiosError<{ message?: string }>;
  return axiosError.response?.data?.message ?? axiosError.message ?? "请求失败";
}

export function ChatDemoPage() {
  const queryClient = useQueryClient();
  const walletQuery = useQuery({
    queryKey: ["wallet", userId],
    queryFn: () => getWallet(userId),
  });
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [latestResult, setLatestResult] =
    useState<ChatCompletionResponse | null>(null);

  const chatMutation = useMutation({
    mutationFn: (nextMessages: ChatMessage[]) =>
      createChatCompletion({
        user_id: userId,
        request_id: createRequestId(),
        feature_code: "chat",
        messages: nextMessages,
      }),
    onSuccess: (result, nextMessages) => {
      setMessages([
        ...nextMessages,
        { role: "assistant", content: result.assistant_message },
      ]);
      setLatestResult(result);
      setInput("");
      queryClient.invalidateQueries({ queryKey: ["wallet", userId] });
      queryClient.invalidateQueries({ queryKey: ["usage-records", userId] });
      queryClient.invalidateQueries({
        queryKey: ["wallet-transactions", userId],
      });
      message.success("对话完成，已按真实 token 结算");
    },
  });

  const submit = () => {
    const content = input.trim();
    if (!content || chatMutation.isPending) {
      return;
    }
    const nextMessages = [...messages, { role: "user" as const, content }];
    setMessages(nextMessages);
    chatMutation.mutate(nextMessages);
  };

  return (
    <div>
      <Typography.Title level={3}>LLM 对话</Typography.Title>
      <Space direction="vertical" size={16} style={{ width: "100%" }}>
        <Card>
          <Space size={32} wrap>
            <Statistic
              title="当前算力余额"
              value={walletQuery.data?.balance ?? "0.000000"}
              suffix="credits"
            />
            {latestResult ? (
              <>
                <Statistic
                  title="本次输入 Token"
                  value={latestResult.input_tokens}
                />
                <Statistic
                  title="本次输出 Token"
                  value={latestResult.output_tokens}
                />
                <Statistic
                  title="本次扣费"
                  value={latestResult.charged_credits}
                  suffix="credits"
                />
              </>
            ) : null}
          </Space>
        </Card>

        <Card title="对话记录">
          <List
            locale={{ emptyText: "还没有消息，先发一条试试。" }}
            dataSource={messages}
            renderItem={(item) => (
              <List.Item>
                <List.Item.Meta
                  title={
                    item.role === "assistant"
                      ? "Assistant"
                      : item.role === "system"
                      ? "System"
                      : "User"
                  }
                  description={
                    <div style={{ whiteSpace: "pre-wrap" }}>{item.content}</div>
                  }
                />
              </List.Item>
            )}
          />
        </Card>

        <Card title="发送消息">
          <Space direction="vertical" size={12} style={{ width: "100%" }}>
            <Input.TextArea
              rows={5}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="输入一条消息，后端会调用真实 LLM，并按 provider 返回的真实 token usage 扣费"
            />
            <Space>
              <Button
                type="primary"
                onClick={submit}
                loading={chatMutation.isPending}
              >
                发送
              </Button>
            </Space>
            {chatMutation.error ? (
              <Typography.Text type="danger">
                {getErrorMessage(chatMutation.error)}
              </Typography.Text>
            ) : null}
          </Space>
        </Card>
      </Space>
    </div>
  );
}
