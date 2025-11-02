import { createListCollection, Select, Portal } from "@chakra-ui/react"

export const MySelect = ({ options, value, onChange, onCancel }) => {
    const collections = createListCollection({
        items: options.map(option => ({
            value: option,
            label: option,
        })),
    })
    
    return (
    <Select.Root value={[value]} collection={collections}
        onValueChange={(v) => onChange(v.value[0])}
        onInteractOutside={(e) => onCancel(e)}
        >
        <Select.HiddenSelect />
        <Select.Control>
            <Select.Trigger>
                <Select.ValueText placeholder="Select role" />
            </Select.Trigger>
            <Select.IndicatorGroup>
                <Select.Indicator />
            </Select.IndicatorGroup>
        </Select.Control>
        <Portal>
            <Select.Positioner>
                <Select.Content>
                    {collections.items.map((item) => (
                        <Select.Item key={item.value} item={item}>
                            <Select.ItemText>{item.label}</Select.ItemText>
                            <Select.ItemIndicator />
                        </Select.Item>
                    ))}
                </Select.Content>
            </Select.Positioner>
        </Portal>
    </Select.Root>
    )
}